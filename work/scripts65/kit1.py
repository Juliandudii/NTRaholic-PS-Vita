import re,sys
P='/home/user/ntraholic-vita-port/port/'
def edit(name, pairs):
    p=P+name; s=open(p,encoding='utf-8').read()
    for a,b in pairs:
        n=s.count(a)
        if n!=1: sys.exit('%s: %d times: %s' % (name,n,a[:120]))
        s=s.replace(a,b)
    open(p,'w',encoding='utf-8').write(s); print(name,'ok',len(pairs))

edit('engine/pad.h',[
 ('float tx[2] = {0, 0}, ty[2] = {0, 0}; bool rear','float tx[2] = {0, 0}, ty[2] = {0, 0}; int tid[2] = {1, 2}; bool rear'),
 ('fingers: 1920x1080 from the bottom left;','fingers: 1920x1080 from the bottom left, tid: which finger it is, from 1 on;')])

edit('engine/vui.h',[
 ('void ui_open(); bool letters_open(','''void ui_push(V2 pivot, float scale, V2 shift = {0, 0}, float alpha = 1, float turn = 0); void ui_pop(); // what is drawn between them grows, moves, fades and turns (1 is once around) together. What a finger can touch stays where it is described
void ui_open(); bool letters_open('''),
 ('V2 at{0, 0}, start{0, 0}, move{0, 0}; float rx = 0, ry = 0, dt = 0; double now = 0; };','V2 at{0, 0}, start{0, 0}, move{0, 0}, vel{0, 0}; /* of the finger, also in the picture in which it is lifted */ int axis = 0; /* once it has moved: 1 to the side, 2 up or down */ float far = 0; /* how far it was from its start at the most */ double downAt = 0; float rx = 0, ry = 0, dt = 0; double now = 0; };'),
 ('void ui_quiet(); // quiet: forgets what is held, when a page opens or closes\nstruct Item { bool on, held, hit; float glow; }; // on: chosen by the buttons; held: a finger is on it; hit: pressed now; glow: 0 to 1, follows "on" smoothly',
  '''void ui_quiet(); // quiet: forgets what is held, when a page opens or closes
extern bool ui_page, ui_edge; // set by app.cpp: a page is open: a second finger counts, and something small is hit from beside it; edge: a finger that comes in from the left edge goes back
struct Item { bool on = false, held = false, hit = false; float glow = 0, push = 0; }; // on: chosen by the buttons; held: a finger is on it; hit: pressed now; glow: 0 to 1, follows "on" smoothly; push: how far it is pressed in, springs back beyond 0
void ui_dip(const Item& i, Area b); // ui_push for a thing that gives way under the finger; ends with ui_pop
bool ui_long(uint32_t id); /* after ui_item: a finger has rested on it for half a second; letting go is no hit any more */ void ui_cancel(); // cancel: the finger does something else now, lifting it presses nothing
int ui_pager(uint32_t id, Area a, int at, int n, float width, float& shift); // views side by side that follow the finger inside a; at: the one now, n: how many; returns the one it turns to; shift: where the view is, in pages
float ui_spring(uint32_t id, float to, float stiff = 260, float damp = 20); void ui_spring_set(uint32_t id, float x, float v = 0); // a number that swings to its target
inline float out3(float t) { t = t < 0 ? 0 : t > 1 ? 1 : t; t = 1 - t; return 1 - t * t * t; } inline float out_back(float t, float s = 1.7f) { t = (t < 0 ? 0 : t > 1 ? 1 : t) - 1; return 1 + (s + 1) * t * t * t + s * t * t; } // from 0 to 1: quick, then slow; the same but a little too far first'''),
 ('extern bool ui_dead, ui_finger; extern uint32_t ui_grab; /* a slider follows the finger: lists stand still */','extern bool ui_dead, ui_finger; extern uint32_t ui_grab; /* a slider or something else follows the finger: lists stand still */'),
])
