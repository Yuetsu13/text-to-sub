import sys,pathlib,json,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'engine'))
from captions import generate,fill_gaps,compact,width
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
    def test_mismatch_rejected(self):
        with self.assertRaises(ValueError):generate({'segments':[]},'原稿')
if __name__=='__main__':unittest.main()
