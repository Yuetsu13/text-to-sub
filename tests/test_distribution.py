import pathlib,unittest,xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parents[1]
class DistributionTest(unittest.TestCase):
 def test_audio_preset(self):
  root=ET.parse(ROOT/'presets/audio-48k.epr').getroot()
  self.assertEqual(root.findtext('DoVideo'),'false')
  self.assertEqual(root.findtext('DoAudio'),'true')
  values={p.findtext('ParamIdentifier'):p.findtext('ParamValue') for p in root.findall('ExporterParam')}
  self.assertEqual(values['ADBEAudioRatePerSecond'],'48000')
  self.assertEqual(values['ADBEAudioNumChannels'],'2')
  self.assertEqual(values['ADBEAudioSampleType'],'1')
  ids={x.attrib['ObjectID'] for x in root if 'ObjectID' in x.attrib}
  for x in root.iter():
   if 'ObjectRef' in x.attrib:self.assertIn(x.attrib['ObjectRef'],ids)
 def test_portable_host(self):
  host=(ROOT/'host/main.jsx').read_text()
  self.assertNotIn('/Applications/',host)
  self.assertIn('File(presetPath)',host)
  self.assertIn("path.join(root,'presets','audio-48k.epr')",(ROOT/'panel.js').read_text())
if __name__=='__main__':unittest.main()
