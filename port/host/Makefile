# Linux build used to test the port. GEN = folder with the C++ made from the game's own DLLs.
GEN ?= gen/cpp
OUT ?= build
ARCH ?=
CXX = ccache g++ $(ARCH)
LINK = g++ $(ARCH)
OPT ?= -O1
INC ?= -I/usr/include/freetype2
CXXFLAGS = -std=gnu++20 $(OPT) -g1 -fno-strict-aliasing -fwrapv -fno-omit-frame-pointer -fnon-call-exceptions -w $(INC) -I../runtime -I../engine -I$(GEN)
GENSRC := $(wildcard $(GEN)/*.cpp)
RTSRC := $(wildcard ../runtime/*.cpp)
ENGSRC := $(wildcard ../engine/*.cpp)
GO := $(GENSRC:$(GEN)/%.cpp=$(OUT)/g/%.o)
RO := $(RTSRC:../runtime/%.cpp=$(OUT)/r/%.o)
EO := $(ENGSRC:../engine/%.cpp=$(OUT)/e/%.o)
NOGL ?=
LIBS = $(if $(NOGL),,-lEGL -lGLESv2) $(XLIBS) -lvorbisfile -lvorbis -logg -lfreetype $(YLIBS) -lz -lpthread -lm
all: $(OUT)/rt_test $(OUT)/ntraholic
# the strict memory test: AddressSanitizer for everything but the memory manager of the C# side, which locks what it has collected and never hands it out again.
# When it runs: GC_EVERY=<pictures> and GC_ALLOC=<new objects> say how often it collects
strict:
	$(MAKE) OPT="-O1 -DGC_POISON" $(OUT)/r/gc.o
	$(MAKE) NOGL=1 LINK="$(CXX) -fsanitize=address" OPT="-O1 -fsanitize=address -fsanitize-address-use-after-scope" $(OUT)/ntraholic
$(OUT)/g/%.o: $(GEN)/%.cpp
	@mkdir -p $(@D); $(CXX) $(CXXFLAGS) -c $< -o $@
$(OUT)/r/%.o: ../runtime/%.cpp ../runtime/rt.h ../runtime/rtapi.h $(GEN)/exports.h $(GEN)/natives.h
	@mkdir -p $(@D); $(CXX) $(CXXFLAGS) -c $< -o $@
$(OUT)/e/%.o: ../engine/%.cpp $(wildcard ../engine/*.h) ../runtime/rt.h ../runtime/rtapi.h $(GEN)/exports.h $(GEN)/natives.h
	@mkdir -p $(@D); $(CXX) $(CXXFLAGS) -c $< -o $@
$(OUT)/h/%.o: %.cpp $(wildcard ../engine/*.h) ../runtime/rt.h ../runtime/rtapi.h $(GEN)/exports.h $(GEN)/natives.h
	@mkdir -p $(@D); $(CXX) $(CXXFLAGS) -c $< -o $@
$(OUT)/rt_test: $(GO) $(RO) $(OUT)/h/rt_test.o
	$(LINK) -rdynamic -Wl,--gc-sections -o $@ $^ -lm
$(OUT)/ntraholic: $(GO) $(RO) $(EO) $(OUT)/h/main.o $(OUT)/h/bot.o $(OUT)/h/rider.o $(OUT)/h/fighter.o $(if $(NOGL),$(OUT)/h/nogl.o)
	$(LINK) -rdynamic -Wl,--gc-sections -o $@ $^ $(LIBS)
TESTE = $(EO) $(if $(NOGL),$(OUT)/h/nogl.o)
$(OUT)/read_test: $(GO) $(RO) $(TESTE) $(OUT)/h/read_test.o
	$(LINK) -rdynamic -Wl,--unresolved-symbols=ignore-all -no-pie -Wl,-z,lazy -o $@ $^ $(LIBS)
$(OUT)/dump: $(GO) $(RO) $(TESTE) $(OUT)/h/dump.o
	$(LINK) -rdynamic -Wl,--unresolved-symbols=ignore-all -no-pie -Wl,-z,lazy -o $@ $^ $(LIBS)
$(OUT)/disk_test: disk_test.cpp ../engine/disk.cpp ../engine/disk.h ../engine/sys.h
	@mkdir -p $(@D); $(LINK) -std=gnu++20 -O1 -w -I../engine -I../runtime -I$(GEN) -o $@ disk_test.cpp ../engine/disk.cpp -lpthread
$(OUT)/space_test: space_test.cpp ../engine/space.h
	@mkdir -p $(@D); $(LINK) -std=gnu++20 -O2 -g -fsanitize=address,undefined -o $@ space_test.cpp
$(OUT)/unlz4_test: unlz4_test.cpp ../engine/unlz4.h
	@mkdir -p $(@D); $(LINK) -std=gnu++20 -O2 -g -fsanitize=address,undefined -o $@ unlz4_test.cpp
$(OUT)/moc_test: moc_test.cpp ../engine/moc3.cpp ../engine/moc3.h ../engine/fast.h
	@mkdir -p $(@D); $(LINK) $(OPT) -std=gnu++20 -O2 -o $@ moc_test.cpp ../engine/moc3.cpp
$(OUT)/vis_test: vis_test.cpp ../engine/moc3.cpp ../engine/moc3.h ../engine/fast.h
	@mkdir -p $(@D); $(LINK) $(OPT) -std=gnu++20 -O2 -o $@ vis_test.cpp ../engine/moc3.cpp
# OLD: folder with the moc3.cpp, moc3.h and fast.h to compare with. Without it the same evaluator without the vector unit is taken (only a real difference in a build for ARM)
OLD ?=
$(OUT)/moc_twin: moc_twin.cpp ../engine/moc3.cpp ../engine/moc3.h ../engine/fast.h
	@mkdir -p $(@D); T="$(LINK) $(OPT) -std=gnu++20 -O2 -w"; $$T -I../engine -DTWIN=a -DMAIN -c -o $@.a.o moc_twin.cpp && $$T -I$(or $(OLD),../engine -DPLAIN) -DTWIN=b -c -o $@.b.o moc_twin.cpp && $$T -o $@ $@.a.o $@.b.o
