/* vita-elf-create writes the list of the system functions that are used (3.7 KB) behind the code and needs that much room before the next page of memory begins.
   Without this the build fails whenever the code happens to end shortly before a page does. */
SECTIONS
{
  .sce_room : { BYTE(0) . = ALIGN(4096); BYTE(0) }
}
INSERT AFTER .eh_frame;
