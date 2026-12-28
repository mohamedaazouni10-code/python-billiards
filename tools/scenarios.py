"""Explicitly staged practice positions, using actual game rules and physics."""
from vector import Vector

def place(g, positions):
    """Pocket all unlisted object balls and place remaining balls at known locations."""
    # Only used by demo/test tooling, never in regular play.
    for b in g.table.balls:
        if b.number==0:
            b.respot(Vector(*positions[0]))
        elif b.number in positions:
            # The caller must retain these balls from its previous position.
            if b.pocketed:
                raise ValueError(f'Ball {b.number} is already pocketed')
            b.position=Vector(*positions[b.number]);b.velocity=Vector()
        else:
            b.pocket()
    g.angle=270
    g.messages=['Practice layout • positions arranged for the demonstration.']

def settle(g, angle, power):
    assert g.shoot(angle,power)
    for i in range(2400):
        g.update(1/60)
        if g.state!='rolling':break
    assert g.state!='rolling'
    return g.last_result
