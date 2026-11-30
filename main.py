import os
import shutil
from pathlib import Path

os.makedirs('/output', exist_ok=True)
source = Path(__file__).resolve().with_name('entry.png')
destination = Path('/output/entry.png')
shutil.copyfile(source, destination)
print(f'{destination} {destination.stat().st_size} bytes')
