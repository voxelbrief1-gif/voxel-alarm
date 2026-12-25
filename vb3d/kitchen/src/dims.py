from stage import *
for n in('wooden_bowl_01','wooden_cutting_board','tea_set_01','wooden_spoon','hamburger_buns','croissant'):
    reset(); e,o=model(n); a,b=bbox(o); print('DIM',n,[round(x,3) for x in b-a],[x.name for x in o][:8])
