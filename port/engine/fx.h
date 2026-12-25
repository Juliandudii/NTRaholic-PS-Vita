// Small things that fly: hearts, coins, sparks, confetti, petals. And the heart that opens and closes the picture.
#pragma once
#include "vui.h"
enum FxKind { FX_HEART, FX_COIN, FX_STAR, FX_SPARK, FX_CONFETTI, FX_PETAL, FX_LEAF, FX_DROP, FX_PUFF, FX_NOTE };
void fx_burst(FxKind k, V2 at, int n, float power = 1, Ink c = 0); // they fly apart and fall; c 0: the kind's own colours
void fx_fly(FxKind k, V2 from, V2 to, int n); // one after the other to a place
void fx_purse(V2 at); void fx_money(V2 from, int amount); // purse: where the money is shown in this picture; money: coins fly there, or fall if it isn't shown
float fx_got(); // 1 at the moment a coin arrives, then back to 0
void fx_draw(); void fx_clear();
void fx_heart_shape(V2* p, int n, V2 mid, float size); // n points of a heart around a middle, clockwise from its notch
void fx_curtain(float t, V2 mid); // black with a heart cut out of it; t 0: all black, 1: nothing of it is left
