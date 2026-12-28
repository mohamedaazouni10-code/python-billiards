"""Entry point. Use --console for a graphics-free match."""
import argparse
from table import Table
from match import Match
from player import Player
from cue import Cue
from engine import PhysicsEngine

def console():
    match=Match(Player('Player 1'),Player('Player 2'),Table(),Cue(),PhysicsEngine())
    print('Cue / Eight — console mode. Enter angle and power or q to quit.')
    while not match.finished:
        print(match.current_player)
        line=input('Angle power> ').strip()
        if line.lower()=='q':return
        try:
            angle,power=map(float,line.split())
            result=match.play_shot(angle,power)
            print('\n'.join(result.messages) or 'Turn passes.')
        except ValueError as exc:print('Invalid input:',exc)
    print(match.winner.name,'wins!')
if __name__=='__main__':
    import sys
    if '--console' in sys.argv:console()
    else:
        from interface import main
        main()
