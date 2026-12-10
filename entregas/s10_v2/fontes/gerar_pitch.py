"""Gera os mesmos seis slides em HTML e PDF, sem capa extra."""
from pathlib import Path
ROOT=Path(__file__).resolve().parent
texto='\n'.join((ROOT/n).read_text() for n in ['base_pitch.txt','conteudo_pitch.py','fecho_pitch.txt'])
exec(compile(texto,str(ROOT/'conteudo_pitch.py'),'exec'))
