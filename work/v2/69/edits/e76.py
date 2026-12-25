# e76: chats: about half the waiting, and a tap on the chat or a button brings the next message at once; holding goes on
import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
L='engine/loop.cpp'
sub('engine/engine.h','void coroutines_run(int phase);','void coroutines_run(int phase); void co_hurry(Mono* m); /* what this script waits for has passed now */ float wait_of(Mono* m, float seconds); // fixes.cpp')
sub(L,'c->until = T_.time + ((O_UnityEngine_WaitForSeconds*)cur)->f_m_Seconds; return; }','c->until = T_.time + wait_of(c->owner, ((O_UnityEngine_WaitForSeconds*)cur)->f_m_Seconds); return; }')
sub(L,'void co_start(Mono* m, Obj* e) { co_begin(m, e); }','void co_start(Mono* m, Obj* e) { co_begin(m, e); }\nvoid co_hurry(Mono* m) { for (Coroutine* c : cors) if (!c->dead && c->owner == m && c->wait == W_TIME && c->until > T_.time) c->until = T_.time; }')
F='engine/fixes.cpp'
s=open('/home/user/ntraholic-vita-port/port/'+F).read()
sub(F,'// ---- the battle: on its easiest level','''// ---- the chat: three and a half seconds for every message were most players' complaint about the phone. Now it is a little more than half of that, and a tap brings the next one at once (phone.cpp)
float wait_of(Mono* m, float s) { return m && m->mt == &TI_conversation_script && !as_it_was() ? s * .55f : s; }

// ---- the battle: on its easiest level''')
Q='engine/phone.cpp'
sub(Q,'  float y = q.y + 8 - off; size_t i = 0; if (tx) for (Transform* k : tx->kids) {','  bool onPhoto = false; float y = q.y + 8 - off; size_t i = 0; if (tx) for (Transform* k : tx->kids) {')
sub(Q,'sk_bubble(b, mine, 1, it.held ? 1.f : it.glow); art(tp[i], b.in(8), 1, .5f); ui_pop(); if (it.hit) {','sk_bubble(b, mine, 1, it.held ? 1.f : it.glow); art(tp[i], b.in(8), 1, .5f); ui_pop(); onPhoto |= it.held || it.hit; if (it.hit) {')
sub(Q,'  float ax = x + 336 + 26, aw = 944 - ax, ay = 0;','''  { // the other side is writing: a tap or a button brings the next message, holding goes on
    static size_t want; static double cameAt; static size_t had; const size_t n = tx ? tx->kids.size() : 0; if (n != had) { had = n; cameAt = ui_in.now; } const bool writes = !may && ans.empty() && page_front() && c->f__StoryScript, chatFinger = q.has(ui_in.start) && !ui_in.drag && !onPhoto; static double padAt; if (ui_in.hit & (PB_OK | PB_SQUARE)) padAt = ui_in.now;
    if (!writes) want = 0; else { if (ui_in.hit & (PB_OK | PB_SQUARE) || (ui_in.up && chatFinger && ui_in.now - ui_in.downAt < .45)) want = n + 1; else if (((ui_in.held & (PB_OK | PB_SQUARE) && ui_in.now - padAt > .45) || (ui_in.touch && chatFinger && ui_in.now - ui_in.downAt > .45)) && ui_in.now - cameAt > .3) want = n + 1; if (want > n) co_hurry((Mono*)raw(c)); } }
  float ax = x + 336 + 26, aw = 944 - ax, ay = 0;''')
sub(Q,'if (asked == ans.empty()) { asked = !ans.empty(); askedAt = ui_in.now; }','if (asked == ans.empty()) { asked = !ans.empty(); askedAt = ui_in.now; } if (asked && ui_in.now - askedAt < .4) ui_in.hit &= ~(uint32_t)PB_OK; /* that was still meant for the message before */')
sub(Q,'"{b_square} Write    {rs} Scroll    {back} Back" : "{rs} Scroll" : "{ok} Answer    {rs} Scroll"','"{b_square} Write    {rs} Scroll    {back} Back" : "{ok} Next    {rs} Scroll" : "{ok} Answer    {rs} Scroll"')
