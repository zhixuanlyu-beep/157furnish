"""Focused anchor and table coverage regressions."""
import tempfile,unittest
from pathlib import Path

from validate_delivery import csv_schema_and_records,github_slug,markdown_anchors,validate_local_anchors


class DeliveryValidationTests(unittest.TestCase):
 def test_markdown_slug_and_explicit_anchor(self):
  content='# 单卫 v3\n\n## 操作流程 {#ops}\n\n<a id="custom"></a>\n'
  self.assertEqual(github_slug('单卫 v3'),'单卫-v3')
  self.assertEqual(markdown_anchors(content),{'单卫-v3','操作流程','ops','custom'})

 def test_broken_anchor_is_detected(self):
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);doc=root/'doc.md';doc.write_text('# 完整\n\n[好](other.md#存在) [坏](other.md#missing) [本页](#完整) [坏本页](#missing)\n',encoding='utf-8');(root/'other.md').write_text('# 存在\n',encoding='utf-8')
   errors=[];validate_local_anchors(doc,errors)
   self.assertEqual(errors,['broken anchor doc.md other.md#missing','broken anchor doc.md #missing'])

 def test_html_same_document_anchor_is_detected(self):
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);page=root/'page.html';page.write_text('<div id="ok"></div><a href="#ok">好</a><a href="#missing">坏</a>',encoding='utf-8')
   errors=[];validate_local_anchors(page,errors)
   self.assertEqual(errors,['broken anchor page.html #missing'])

 def test_csv_schema_missing_column_and_record(self):
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);p=root/'table.csv';p.write_text('revision,layout_sha256,路线\nR2,sha,a\n',encoding='utf-8-sig',newline='')
   errors,rows=csv_schema_and_records(p,['路线','状态'],'路线',['a','b'],'x')
   self.assertTrue(any('table schema differs' in e for e in errors));self.assertEqual(rows,[])
   p.write_text('revision,layout_sha256,路线,状态\nR2,sha,a,ok\n',encoding='utf-8-sig',newline='')
   errors,rows=csv_schema_and_records(p,['路线','状态'],'路线',['a','b'],'x')
   self.assertEqual(errors,["table record coverage differs table.csv missing=['b'] extra=[]"]);self.assertEqual(len(rows),1)

 def test_composite_int_keys_match_csv_strings_and_duplicates_fail(self):
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);p=root/'table.csv'
   p.write_text('revision,layout_sha256,流程,宽mm,轴向\nR2,sha,放篮,600,600×400\nR2,sha,放篮,600,600×400\n',encoding='utf-8-sig',newline='')
   errors,rows=csv_schema_and_records(p,['流程','宽mm','轴向'],['流程','宽mm','轴向'],[('放篮',600,'600×400'),(None,620,None)],'x')
   self.assertEqual(errors,["table record coverage differs table.csv missing=[('', '620', '')] extra=[('放篮', '600', '600×400')]"])
   self.assertEqual(len(rows),2)

if __name__=='__main__':unittest.main()
