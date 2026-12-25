#include <cstdint>
#include <cstring>
static uint8_t *a,*b; static const uintptr_t *p,*q;
extern "C" void __sanitizer_cov_8bit_counters_init(uint8_t*s,uint8_t*e){a=s;b=e;}
extern "C" void __sanitizer_cov_pcs_init(const uintptr_t*s,const uintptr_t*e){p=s;q=e;}
extern "C" uint8_t* cov_at(){return a;} extern "C" int cov_n(){return b-a;} extern "C" void cov_reset(){memset(a,0,b-a);}
extern "C" uintptr_t cov_pc(int i){return p[2*i];} extern "C" uintptr_t cov_base(){return (uintptr_t)&cov_at;}
