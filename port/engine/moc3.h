// Evaluator for Live2D models (.moc3): parameters in, moved vertices out.
#pragma once
#include <stdint.h>
#include <stddef.h>
struct MV2 { float x, y; };
enum { MC_PART, MC_DEF, MC_WARP, MC_ROT, MC_MESH, MC_PARAM, MC_KPART, MC_KWARP, MC_KROT, MC_KMESH, MC_KPOS, MC_PBIDX, MC_KB, MC_PB, MC_KEYS, MC_UV, MC_IDX, MC_MASK, MC_DOG, MC_DOGO, MC_GLUE, MC_GINFO, MC_KGLUE, MC_N };
struct Moc { const uint8_t* b; const uint32_t* o; const int32_t* c; template <class T> const T* s(int i) const { return (const T*)(b + o[i]); } };
bool moc_open(const void* data, size_t size, Moc& m);
struct Moc3Model {
  Moc moc; float *param, *lastParam, *partOp, *partTotal, *lastPartOp; const char **paramIds, **partIds, **meshIds;
  MV2 *pos, **posPtr; const MV2** uvPtr; const uint16_t** idxPtr; const int32_t** maskPtr; float *op, *opKey; int32_t *drawOrder, *renderOrder, *vbase; uint8_t *dyn, *con, *keep, *late; /* keep: needed even while it can't be seen (a mask, or glued to another part); late: hidden, its points are from an earlier picture */ float (*box)[4]; /* the smallest rectangle around each part */
  int32_t* pbi; float* pbt; uint8_t *pbDirty, *kbDirty, *defDirty, *defOn, *pbOut, *kbOut; MV2 *grid, *ring; int32_t *gbase, *rbase; uint8_t* ringed; /* ring: the grids with one more row of points around them, made when a point lies outside (ringed) */ MV2* cells; uint16_t* runs; int32_t *cellAt, *runAt; uint8_t* sorted; int unsorted; /* parts with a single shape: their points always lie in the same cells of their grid, so they are sorted by cell once (sorted: 0 not yet, 1 in the grid, 2 in the one with the ring, 3 not possible; unsorted: the first part that is still to do) */ float *dOp, *dScale, *dAng, *dOx, *dOy; int8_t *dRx, *dRy; int32_t *order, *partOrder; bool first, later; /* later: the first points of its parts are worked out with moc3_rest, a few at a time */ uint32_t rev; int32_t at; /* the picture it was last worked out for */
};
size_t moc3_size(const Moc& m); Moc3Model* moc3_init(const Moc& m, void* mem, size_t size); void moc3_update(Moc3Model* m); bool moc3_rest(Moc3Model* m, int points = 1 << 30); /* parts whose points are missing, until about so many are done; true: there are more */
Moc3Model* moc3_begin(const Moc& m, void* mem); void moc3_seen(Moc3Model* m); /* the same as moc3_init in small steps: memory of the right size that is already cleared; then moc3_rest, or moc3_seen for the parts that can be seen */ bool moc3_sort(Moc3Model* m, int points); // the next parts by cell, until about so many points are done; true: there is more to do
