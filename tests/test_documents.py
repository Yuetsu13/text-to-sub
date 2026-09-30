import sys,pathlib,tempfile,zipfile,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'engine'))
from documents import read_script
class DocumentsTest(unittest.TestCase):
 def test_txt_encodings(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'script.txt'
   for encoding in ('utf-8-sig','utf-16','cp932'):
    p.write_bytes('日本語の原稿。'.encode(encoding));self.assertEqual(read_script(p),'日本語の原稿。')
 def test_docx_paragraphs(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'script.docx'
   with zipfile.ZipFile(p,'w') as z:z.writestr('word/document.xml','<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>日本語</w:t></w:r><w:r><w:t>原稿。</w:t></w:r></w:p><w:p><w:r><w:t>次の段落。</w:t></w:r></w:p></w:body></w:document>')
   self.assertEqual(read_script(p),'日本語原稿。\n次の段落。')
 def test_unsupported_format(self):
  with self.assertRaises(ValueError):read_script('script.pdf')
if __name__=='__main__':unittest.main()
