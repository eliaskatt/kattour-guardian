#!/usr/bin/env python3
"""Repository CLI entry point for the bundled design-focused skill auditor."""
from pathlib import Path
import runpy
import sys

SKILL_SCRIPTS = Path(__file__).resolve().parents[1] / 'skills' / 'kattour-guardian' / 'scripts'
sys.path.insert(0, str(SKILL_SCRIPTS))
runpy.run_path(str(SKILL_SCRIPTS / 'design_audit.py'), run_name='__main__')
