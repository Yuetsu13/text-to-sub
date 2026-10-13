"""原稿を保持する日本語字幕の分割・整形。"""
import math,re,unicodedata
from functools import lru_cache
import budoux

class AlignmentTimingError(ValueError):
    """An entire required sentence has no usable audio time."""

def compact(text): return re.sub(r'\s','',text)
def width(text): return sum(1 if unicodedata.east_asian_width(c) in 'WF' else .5 for c in text if c not in '\r\n')
def timestamp(t):
    n=round(t*1000)
    return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'
def srt(cues):
    return '\n\n'.join(f'{i}\n{timestamp(c["start"])} --> {timestamp(c["end"])}\n{c["text"]}' for i,c in enumerate(cues,1))+'\n'
def fill_gaps(cues,threshold):
    result=[dict(c) for c in cues]
    for a,b in zip(result,result[1:]):
        gap=b['start']-a['end']
        if 0<gap<threshold: a['end']=b['start']
    return result


def refine_onsets(aligned,segments):
    import copy
    result=copy.deepcopy(aligned)
    words=[w for s in result['segments'] for w in s['words']]
    text=''.join(compact(w['word']) for w in words)
    starts=[];n=0
    for w in words:starts.append(n);n+=len(compact(w['word']))
    changes=[]
    for seg in segments:
        prefix=compact(seg['text'])[:4]
        if len(prefix)<4:continue
        matches=[i for i,p in enumerate(starts) if text.startswith(prefix,p) and 0<words[i]['start']-seg['start']<=.5]
        if len(matches)!=1:continue
        i=matches[0];j=i
        while j>0 and words[j-1]['start']==words[j-1]['end']==words[i]['start']:j-=1
        if j and words[j-1]['end']>seg['start']:continue
        for k in range(j,i+1):
            old=words[k]['start'];words[k]['start']=seg['start']
            if words[k]['end']==old and k<i:words[k]['end']=seg['start']
        changes.append({'text':prefix,'start':seg['start']})
    return result,changes

def generate(aligned,source,lines=2,columns=24,close_gaps=False,long_gap=1.0,keep_period=True):
    if lines not in (1,2,3) or not 8<=columns<=60 or not math.isfinite(long_gap) or not .1<=long_gap<=10:
        raise ValueError('字幕設定の値が範囲外です。')
    source=source.strip().replace('\r','').replace('\n','')
    words=[w for seg in aligned['segments'] for w in seg['words']]
    chars=[]
    for w in words:
        token=compact(w['word']);start=float(w['start']);end=float(w['end'])
        # An aligner token may contain both sides of a sentence boundary.
        # Interpolate only those tokens instead of treating both sentences as simultaneous.
        if re.search(r'[。！？][」』）】]*[^。！？」』）】]',token):
            spoken=sum(c not in '、。！？」』）】' for c in token);n=0
            for c in token:
                a=start+(end-start)*n/max(1,spoken)
                if c not in '、。！？」』）】':n+=1
                chars.append((c,a,start+(end-start)*n/max(1,spoken)))
        else:chars.extend((c,start,end) for c in token)
    text=''.join(x[0] for x in chars)
    if not text or text!=compact(source): raise ValueError('原稿と位置合わせ結果が一致しません。')
    if any(not math.isfinite(x[1]) or not math.isfinite(x[2]) or x[1]<0 or x[2]<x[1] for x in chars):
        raise ValueError('位置合わせの時刻が不正です。')
    # Unspoken punctuation follows the preceding spoken unit, including zero-duration tokens.
    for i,(c,start,end) in enumerate(chars):
        if i and c in '、。！？」』）】':chars[i]=(c,chars[i-1][2],chars[i-1][2])
    positions=[i for i,c in enumerate(source) if not c.isspace()]
    def extract(a,b): return source[positions[a]:positions[b-1]+1]
    # Sentence boundaries are mandatory, independent of length, quotes or token safety.
    mandatory={m.end() for m in re.finditer(r'[。！？]+[」』）】]*',text)}
    a=0
    for b in sorted(mandatory|{len(text)}):
        if b>a and max(c[2] for c in chars[a:b])<=min(c[1] for c in chars[a:b]):
            raise AlignmentTimingError('原稿の一文に音声の時刻を割り当てられませんでした。音声に対応する発話があるか確認してください。')
        a=b
    semantic={0,len(text)};p=0
    for chunk in budoux.load_default_japanese_parser().parse(text):
        p+=len(chunk);semantic.add(p)
    semantic|={i+1 for i,c in enumerate(text) if c in '、。！？'}
    protected=set()
    for m in re.finditer(r'[A-Za-z0-9][A-Za-z0-9,._-]*|といった|として|について|において',text):
        protected.update(range(m.start()+1,m.end()))
    for m in re.finditer(r'「[^」]*」|『[^』]*』',text):
        if width(m.group())<=columns:protected.update(range(m.start()+1,m.end()))
    semantic-=protected
    semantic|=mandatory
    safe={b for b in range(1,len(text)) if chars[b][1]>=chars[b-1][2] and (chars[b][1]>chars[b-1][1] or text[b-1] in '、。！？」』）】') and b not in protected and text[b] not in '、。，．！？）」』】' and text[b-1] not in '「（『【'}
    # Zero-duration script-only tokens remain with the following spoken unit.
    safe={b for b in safe if chars[b-1][2]>chars[b-1][1] or text[b-1] in '、。！？」』）】'}
    safe|=mandatory-{len(text)}
    for b in mandatory-{len(text)}:
        if chars[b-1][2]>chars[b][1]:
            # Shared/overlapping timestamps at a sentence boundary cannot justify merging.
            boundary=(chars[b-1][2]+chars[b][1])/2
            for i in range(b):
                c,s,e=chars[i];chars[i]=(c,min(s,boundary),min(e,boundary))
            for i in range(b,len(chars)):
                c,s,e=chars[i];chars[i]=(c,max(s,boundary),max(e,boundary))
    def ending(b):return text[:b].rstrip('」』）】')[-1:]
    punctuation={b for b in safe if ending(b) in '、。！？'}
    @lru_cache(None)
    def wrap(a,b):
        if width(extract(a,b))<=columns:return extract(a,b)
        if lines==1:return None
        options=sorted({a,b}|{k for k in semantic if a<k<b})
        best={a:(0,[])}
        for _ in range(lines):
            nxt={}
            for k,(score,parts) in best.items():
                for z in options:
                    if z<=k:continue
                    piece=extract(k,z);w=width(piece)
                    if w>columns:continue
                    val=score+(columns-w)**2
                    if z not in nxt or val<nxt[z][0]:nxt[z]=(val,parts+[piece])
            if b in nxt:return '\n'.join(nxt[b][1])
            best=nxt
        return None
    bs=[0]+sorted(safe)+[len(text)];dp={0:(0,[])}
    for b in bs[1:]:
        best=(float('inf'),[])
        for a in reversed(bs):
            if a>=b or a not in dp:continue
            if b-a>columns*lines*2+8:break
            if any(a<k<b for k in mandatory):continue
            duration=chars[b-1][2]-chars[a][1]
            if duration<=0:continue
            caption=wrap(a,b)
            if caption is None:continue
            cost=1.0+((width(caption)-columns*lines*.78)/(columns*lines))**2
            cost+=max(0,duration-6)**2*2+max(0,1.0-duration)**2*5
            if b<len(text):
                gap=chars[b][1]-chars[b-1][2]
                cost+=0 if ending(b) in '。！？' else 1 if ending(b)=='、' else 4 if b in semantic else 14
                cost-=min(gap,.8)*2
                if text[a:b].endswith(('もしくは','大きな','小さな','ための','という')):cost+=4
            # Crossing a feasible comma is much worse than ending the cue there.
            cost+=sum(18 for k in punctuation if a<k<b)
            val=dp[a][0]+cost
            if val<best[0]:best=(val,dp[a][1]+[(a,b,caption)])
        if math.isfinite(best[0]):dp[b]=best
    if len(text) not in dp:
        raise ValueError('句点で区切るための時刻、または文字数が不足しています。原稿と音声、1行の文字数を確認してください。')
    cues=[dict(start=round(chars[a][1],3),end=round(chars[b-1][2],3),text=t) for a,b,t in dp[len(text)][1]]
    if compact(''.join(c['text'] for c in cues))!=compact(source):raise ValueError('字幕の文字検証に失敗しました。')
    if any(a['end']>b['start'] for a,b in zip(cues,cues[1:])):raise ValueError('字幕の時刻が重複しています。')
    if close_gaps:cues=fill_gaps(cues,long_gap)
    warnings=[]
    for i,c in enumerate(cues,1):
        if c['end']-c['start']<.7:warnings.append(f'字幕{i}の表示時間が短いため、確認してください。')
    if not keep_period:
        for cue in cues:cue['text']=re.sub(r'。(?=[」』）】]*$)','',cue['text'])
    return cues,warnings
