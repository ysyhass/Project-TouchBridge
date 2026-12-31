// Replaces android::meminfo::ReadPerProcessGpuMem in the guest. The guest has no
// GPU BPF map, so the real function aborts; this one returns no GPU data instead.
// The symbol name is set by hand (asm label) so it matches the library's name
// exactly, whatever C++ library the shim is built with.

#define REAL_NAME "_ZN7android7meminfo20ReadPerProcessGpuMemEPNSt3__113unordered_mapIjmNS1_4hashIjEENS1_8equal_toIjEENS1_9allocatorINS1_4pairIKjmEEEEEE"

extern "C" void oneos_read_gpu_mem_noop(void* out) __asm__(REAL_NAME);

extern "C" void oneos_read_gpu_mem_noop(void* out) {
    (void)out;  // leave the caller's map empty; never touch the missing BPF map
}
