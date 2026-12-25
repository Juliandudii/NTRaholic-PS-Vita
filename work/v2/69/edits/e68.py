import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
# the courier: found by number and age, never by a pointer kept from an earlier picture
sub('engine/ride.cpp','static Transform* birdOf; static uint32_t birdBorn;\n','\n')
sub('engine/ride.cpp','static Transform* bird() { if (birdOf && birdBorn && !birdOf->dead && birdOf->born == birdBorn) return birdOf; birdOf = game_at("bird0_0(Clone)"); birdBorn = birdOf ? birdOf->born : 0; return birdOf; } // the original\'s name for the courier',
 'static Transform* bird() { static int id; static uint32_t born; UObj* o = by_id(id); if (o && !o->dead && o->born == born) return (Transform*)o; /* by its number: what a pointer from an earlier picture shows may be gone, and its place used for something else */ Transform* t = game_at("bird0_0(Clone)"); id = t ? t->id : 0; born = t ? t->born : 0; return t; } // the original\'s name for the courier')
sub('engine/games.cpp','static Kind kind; static Mono* script; // script: only good for this picture','static Kind kind; static Mono* script; static int kindAt; // script: only good for this picture, and only in the scene (kindAt) in which it was found')
sub('engine/games.cpp','kind = kind_now(); go_on_look(); if (kind != was)','kind = kind_now(); kindAt = g_sceneNo; go_on_look(); if (kind != was)')
sub('engine/games.cpp','void games_draw() {\n  if (page_any()) kind = kind_now(); static Kind shown; static float in;','void games_draw() {\n  if (kindAt != g_sceneNo) { kindAt = g_sceneNo; script = nullptr; goOn = nullptr; kind = kind_now(); } /* a new scene since games_frame: what was found there is gone */ if (page_any()) kind = kind_now(); static Kind shown; static float in;')
