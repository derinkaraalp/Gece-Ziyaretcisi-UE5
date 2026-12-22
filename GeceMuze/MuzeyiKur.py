"""Run once using Tools > Execute Python Script in a clean Third Person Blueprint project."""
from pathlib import Path
import sys
import traceback
import unreal as ue
source = str(Path(__file__).resolve().parent / 'Content' / 'Python')
if source not in sys.path:
    sys.path.insert(0, source)
try:
    import gece_pie
    import gece_import
    gece_pie.register()
    gece_import.setup()
except Exception as exc:
    ue.log_error(traceback.format_exc())
    ue.EditorDialog.show_message('Gece Ziyaretçisi', str(exc)+'\nAyrıntılar için Output Log penceresini aç.',ue.AppMsgType.OK)
    raise
