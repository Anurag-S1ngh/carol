"""Start with CAROL_MODE=home or stage. CAROL_LOCAL=1 means no outside calls at all."""
import os
import pathlib

from app import gateway, stage
from app.local import speak as stand_in
from app.server import create_app

mode = os.environ.get("CAROL_MODE", "stage")  # the one without mail is the safe default
local = os.environ.get("CAROL_LOCAL") == "1"
data = pathlib.Path(os.environ.get("CAROL_DATA", f"data/{mode}"))
app = create_app(mode, data,
                 gmail=gateway.mail if mode == "home" else None,
                 ask=None if local else gateway.ask,
                 listen=None if local else gateway.listen,
                 speak=stand_in if local else gateway.speak,
                 google=os.environ.get("CAROL_GOOGLE_CLIENT", stage.GOOGLE_CLIENT) if mode == "stage" else "")
