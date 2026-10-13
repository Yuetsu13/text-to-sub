import sys,pathlib,json,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'engine'))
from captions import generate,fill_gaps,compact,width,AlignmentTimingError
class CaptionsTest(unittest.TestCase):
    def test_gap_threshold_and_immutable_starts(self):
        cues=[dict(start=0,end=1,text='一'),dict(start=1.2,end=2,text='二'),dict(start=3,end=4,text='三')]
        result=fill_gaps(cues,1)
        self.assertEqual([x['start'] for x in result],[0,1.2,3]);self.assertEqual([x['end'] for x in result],[1.2,2,4]);self.assertEqual(cues[0]['end'],1)
    def test_no_punctuation_tail_and_no_pauses(self):
        source='今日はとても良い天気なので公園まで歩いて行きます'
        raw={'segments':[{'words':[dict(word=c,start=i*.2,end=(i+1)*.2) for i,c in enumerate(source)]}]}
        cues,_=generate(raw,source,lines=1,columns=8)
        self.assertEqual(compact(''.join(c['text'] for c in cues)),source)
        self.assertTrue(all('\n' not in c['text'] and width(c['text'])<=8 for c in cues))
    def test_all_modes(self):
        source='今日は公園を歩きました。風が穏やかで、木々の葉が静かに揺れていました。帰り道に図書館へ寄り、新しい本を借りました。'
        raw={'segments':[{'words':[dict(word=c,start=i*.2,end=(i+1)*.2) for i,c in enumerate(source)]}]}
        for lines in (1,2,3):
            base,_=generate(raw,source,lines=lines)
            closed,_=generate(raw,source,lines=lines,close_gaps=True)
            self.assertEqual(compact(''.join(c['text'] for c in base)),compact(source))
            self.assertEqual([c['start'] for c in base],[c['start'] for c in closed])
            self.assertTrue(all(len(c['text'].splitlines())<=lines and all(width(l)<=24 for l in c['text'].splitlines()) for c in base))
            self.assertTrue(all(a['end']<=b['start'] for a,b in zip(closed,closed[1:])))
    def test_commas_prefer_cue_boundaries(self):
        source='今日は公園へ行き、友達と散歩して、家に帰りました。'
        raw={'segments':[{'words':[dict(word=c,start=i*.2,end=(i+1)*.2) for i,c in enumerate(source)]}]}
        cues,_=generate(raw,source,lines=2,columns=24)
        self.assertTrue(all('、' not in c['text'][:-1] for c in cues))
        self.assertEqual(compact(''.join(c['text'] for c in cues)),source)
    def test_zero_duration_punctuation_and_period_option(self):
        source='今日は晴れです。明日は雨です。'
        words=[];time=0
        for c in source:
            words.append(dict(word=c,start=time,end=time if c=='。' else time+.2))
            if c!='。':time+=.2
        raw={'segments':[{'words':words}]}
        kept,_=generate(raw,source,columns=24)
        removed,_=generate(raw,source,columns=24,keep_period=False)
        self.assertEqual(len(kept),2)
        self.assertEqual([c['text'] for c in removed],['今日は晴れです','明日は雨です'])
        self.assertEqual([(c['start'],c['end']) for c in kept],[(c['start'],c['end']) for c in removed])
    def test_period_before_closing_quote(self):
        source='「これで完了です。」'
        raw={'segments':[{'words':[dict(word=c,start=i*.2,end=(i+1)*.2) for i,c in enumerate(source)]}]}
        cues,_=generate(raw,source,keep_period=False)
        self.assertEqual(cues[0]['text'],'「これで完了です」')
    def test_sentence_boundary_inside_aligner_token_and_quote(self):
        for source in ['はい。次です。', '「はい。次です。」', 'はい。いいえ。最後です。']:
            raw={'segments':[{'words':[dict(word=source,start=0,end=2)]}]}
            for lines in (1,2,3):
                cues,_=generate(raw,source,lines=lines,columns=24)
                self.assertEqual(len(cues),source.count('。'))
                self.assertTrue(all('。' not in c['text'].rstrip('」』）】')[:-1] for c in cues))
                self.assertEqual(compact(''.join(c['text'] for c in cues)),source)
                self.assertTrue(all(a['end']<=b['start'] for a,b in zip(cues,cues[1:])))
    def test_short_sentence_must_stay_separate(self):
        raw={'segments':[{'words':[dict(word='はい。',start=0,end=.1),dict(word='次です。',start=.1,end=2)]}]}
        cues,_=generate(raw,'はい。次です。')
        self.assertEqual([c['text'] for c in cues],['はい。','次です。'])
    def test_missing_sentence_timing_never_silently_merges(self):
        raw={'segments':[{'words':[dict(word='はい。',start=0,end=0),dict(word='次です。',start=0,end=2)]}]}
        with self.assertRaises(AlignmentTimingError):generate(raw,'はい。次です。')
    def test_mismatch_rejected(self):
        with self.assertRaises(ValueError):generate({'segments':[]},'原稿')
if __name__=='__main__':unittest.main()
