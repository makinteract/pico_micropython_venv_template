from pyblinkpico_text import *

# Limitation, punctiuation not supported
character_disp = character()
# A single character
character_disp.show('a')
# Scroll
character_disp.scroll('Hello World')