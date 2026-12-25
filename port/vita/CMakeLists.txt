# Console build. GEN = folder with the C++ that il2c makes from the DLLs of your own copy of the game.
cmake_minimum_required(VERSION 3.16)
if(NOT DEFINED CMAKE_TOOLCHAIN_FILE)
  set(CMAKE_TOOLCHAIN_FILE "$ENV{VITASDK}/share/vita.toolchain.cmake" CACHE PATH "toolchain file")
endif()
project(ntraholic C CXX)
include("${VITASDK}/share/vita.cmake" REQUIRED)
set(GEN "${CMAKE_CURRENT_SOURCE_DIR}/../gen/cpp" CACHE PATH "translated C#")
set(TITLEID "NTRA00001")
find_program(CCACHE ccache)
if(CCACHE)
  set(CMAKE_CXX_COMPILER_LAUNCHER ${CCACHE})
endif()
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -std=gnu++20 -mthumb -mcpu=cortex-a9 -mtune=cortex-a9 -mfpu=neon -mfloat-abi=hard -ffunction-sections -fdata-sections -fno-strict-aliasing -fwrapv -w -Wno-psabi")
set(CMAKE_CXX_FLAGS_RELEASE "")
file(GLOB GENSRC CONFIGURE_DEPENDS ${GEN}/*.cpp)
file(GLOB PORTSRC CONFIGURE_DEPENDS ../runtime/*.cpp ../engine/*.cpp)
set_source_files_properties(${GENSRC} PROPERTIES COMPILE_OPTIONS "-O2;-fno-gcse")
set_source_files_properties(${PORTSRC} main.cpp trophy.cpp PROPERTIES COMPILE_OPTIONS "-O2;-ffast-math;-fno-finite-math-only")
add_executable(ntraholic ${GENSRC} ${PORTSRC} main.cpp trophy.cpp)
set_target_properties(ntraholic PROPERTIES LINK_DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/room.ld)
target_include_directories(ntraholic PRIVATE ../runtime ../engine ${GEN} ${VITASDK}/arm-vita-eabi/include/freetype2)
target_link_libraries(ntraholic -Wl,--gc-sections -Wl,-q -Wl,-z,nocopyreloc -Wl,-T,${CMAKE_CURRENT_SOURCE_DIR}/room.ld
  vitaGL vitashark SceShaccCgExt SceShaccCg_stub taihen_stub mathneon vorbisfile vorbis ogg freetype png bz2 z m
  SceAppMgr_stub SceAppUtil_stub SceAudio_stub SceCommonDialog_stub SceCtrl_stub SceDisplay_stub SceGxm_stub SceIofilemgr_stub SceKernelDmacMgr_stub SceKernelThreadMgr_stub SceLibKernel_stub SceMotion_stub SceNpTrophy_stub_weak ScePhotoExport_stub_weak ScePower_stub SceRtc_stub SceSysmem_stub SceSysmodule_stub SceTouch_stub)
set(VITA_MKSFOEX_FLAGS "${VITA_MKSFOEX_FLAGS} -d ATTRIBUTE2=12")
vita_create_self(eboot.bin ntraholic UNSAFE)
vita_create_vpk(ntraholic.vpk ${TITLEID} eboot.bin VERSION 03.01 NAME "Ntraholic"
  FILE sce_sys/icon0.png sce_sys/icon0.png
  FILE sce_sys/pic0.png sce_sys/pic0.png
  FILE sce_sys/pic0.png tailor/boot.png
  FILE sce_sys/livearea/contents/bg0.png sce_sys/livearea/contents/bg0.png
  FILE sce_sys/livearea/contents/startup.png sce_sys/livearea/contents/startup.png
  FILE sce_sys/livearea/contents/template.xml sce_sys/livearea/contents/template.xml
  FILE sce_sys/trophy/NTRA00001_00/TROPHY.TRP sce_sys/trophy/NTRA00001_00/TROPHY.TRP
  FILE sce_sys/manual/001.png sce_sys/manual/001.png
  FILE sce_sys/manual/002.png sce_sys/manual/002.png
  FILE sce_sys/manual/003.png sce_sys/manual/003.png
  FILE sce_sys/manual/004.png sce_sys/manual/004.png
  FILE ../tailor/port.pack tailor/port.pack
  FILE ../tailor/land.pack tailor/land.pack
  FILE ../tailor/texts.tsv tailor/texts.tsv
  FILE ../tailor/letters.bin tailor/letters.bin
  FILE ../tailor/order.bin tailor/order.bin
  FILE ../fonts/PortSans-Regular.ttf fonts/PortSans-Regular.ttf
  FILE ../fonts/PortSans-Bold.ttf fonts/PortSans-Bold.ttf
  FILE ../fonts/PortBrush.ttf fonts/PortBrush.ttf
  FILE ../fonts/PortIcons.ttf fonts/PortIcons.ttf
  FILE ../fonts/PortUI-Medium.ttf fonts/PortUI-Medium.ttf
  FILE ../fonts/PortUI-Bold.ttf fonts/PortUI-Bold.ttf
  FILE ../fonts/PortCJK-JP.otf fonts/PortCJK-JP.otf
  FILE ../fonts/PortCJK-SC.otf fonts/PortCJK-SC.otf
  FILE ../fonts/PortCJK-TC.otf fonts/PortCJK-TC.otf
  FILE ../fonts/PortCJK-KR.otf fonts/PortCJK-KR.otf
  FILE ../fonts/OFL.txt fonts/OFL.txt)
