// Saves and settings: files that a thread of their own writes and reads (disk.cpp).
#pragma once
#include <memory>
#include <string>
#include <vector>
void disk_write(const std::string& path, std::string data); /* replaces the whole file or changes nothing; what it held before stays as path + ".old" */ void disk_keep(const std::string& path, const std::string& name); /* the next write of this file leaves what it held before under this name instead, in the same folder; no name: nowhere */
void disk_move(const std::string& from, const std::string& to); void disk_remove(const std::string& path);
bool disk_read(const std::string& path, std::string& out, size_t at = 0, size_t most = (size_t)-1); bool disk_there(const std::string& path); // also what is not written yet
bool disk_older(const std::string& path, std::string& out); // what the file held before, when its content makes no sense
struct DiskPart { int state = 0; std::string data; }; std::shared_ptr<DiskPart> disk_ask(const std::string& path, size_t at, size_t n); int disk_state(const DiskPart& p); // read in the background: 0 on its way, 1 here, 2 there is nothing
void disk_rest(); /* waits until everything is written */ bool disk_failed(); /* something could not be written */ bool disk_failed(std::vector<std::string>& paths); // everything is done, and these files could not be written; they are told once
bool disk_repaired(std::string& path); // a damaged file was replaced by what it held before; every one is told once
