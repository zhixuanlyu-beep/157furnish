"""Write the Blender-side environment fingerprint used to bind model evidence."""
import json,sys
from pathlib import Path
sys_path=Path(__file__).resolve().parent
sys.path.insert(0,str(sys_path))
from common import bound
import bpy

record=bound({'tool':'Blender environment probe','purpose':'bind model-stage evidence to the current Blender program'})
record['environment']=bound({'purpose':'probe'})['environment']
(sys_path.parent/'reports').mkdir(exist_ok=True)
(sys_path.parent/'reports/blender_environment.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'stage':record['environment']['stage'],'blender':record['environment']['blender']},ensure_ascii=False))
