/* Öffentlicher Labortest. Ausschließlich fester, bekannter Testseed
 * 00,01,...,5f. Keine Benutzerschlüssel, keine Wallet und keine Dateien.
 * Die Eingabe besteht aus den beiden 64-Byte-Digests des Python-Tests.
 */
#include <openssl/evp.h>
#include <openssl/err.h>
#include <openssl/params.h>
#include <openssl/core_names.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define CHECK(x) do { if (!(x)) { fprintf(stderr,"Testfehler Zeile %d\n",__LINE__); ERR_print_errors_fp(stderr); exit(1); } } while(0)
static const char ALG[]="SLH-DSA-SHAKE-256s";
static EVP_PKEY *testkey(unsigned char pub[64]){
    EVP_PKEY_CTX *k=EVP_PKEY_CTX_new_from_name(NULL,ALG,NULL);
    EVP_PKEY *v=NULL;
    unsigned char seed[96];
    for(size_t i=0;i<96;i++)seed[i]=(unsigned char)i;
    OSSL_PARAM args[]={OSSL_PARAM_construct_octet_string(OSSL_PKEY_PARAM_SLH_DSA_SEED,seed,96),
                       OSSL_PARAM_construct_end()};
    CHECK(k && EVP_PKEY_keygen_init(k)>0 && EVP_PKEY_CTX_set_params(k,args)>0);
    CHECK(EVP_PKEY_generate(k,&v)>0);
    size_t n=0;
    CHECK(EVP_PKEY_get_octet_string_param(v,OSSL_PKEY_PARAM_PUB_KEY,pub,64,&n)>0 && n==64);
    CHECK(memcmp(pub,seed+64,32)==0);
    EVP_PKEY_CTX_free(k);
    return v;
}
static int verify(EVP_PKEY *k,const unsigned char *m,const unsigned char *s,size_t n){
    EVP_MD_CTX *v=EVP_MD_CTX_new();
    CHECK(v && EVP_DigestVerifyInit_ex(v,NULL,NULL,NULL,NULL,k,NULL)>0);
    int ok=EVP_DigestVerify(v,s,n,m,64);
    EVP_MD_CTX_free(v);
    return ok;
}
int main(void){
    unsigned char orig[64],recovered[64],msg[64],other[64],sig[29792];
    EVP_PKEY *initial=testkey(orig);
    EVP_PKEY_free(initial);
    CHECK(fwrite(orig,1,64,stdout)==64 && fflush(stdout)==0);
    CHECK(fread(msg,1,64,stdin)==64 && fread(other,1,64,stdin)==64);
    CHECK(memcmp(msg,other,64)!=0);
    EVP_PKEY *restored=testkey(recovered);
    CHECK(memcmp(orig,recovered,64)==0);
    int one=1;
    OSSL_PARAM opts[]={OSSL_PARAM_construct_int(OSSL_SIGNATURE_PARAM_DETERMINISTIC,&one),
                       OSSL_PARAM_construct_end()};
    EVP_MD_CTX *s=EVP_MD_CTX_new();
    CHECK(s && EVP_DigestSignInit_ex(s,NULL,NULL,NULL,NULL,restored,opts)>0);
    size_t n=sizeof(sig);
    CHECK(EVP_DigestSign(s,sig,&n,msg,64)==1 && n==sizeof(sig));
    EVP_MD_CTX_free(s);
    EVP_PKEY_free(restored);
    EVP_PKEY_CTX *ctx=EVP_PKEY_CTX_new_from_name(NULL,ALG,NULL);
    EVP_PKEY *public_only=NULL;
    OSSL_PARAM args[]={OSSL_PARAM_construct_octet_string(OSSL_PKEY_PARAM_PUB_KEY,orig,64),
                       OSSL_PARAM_construct_end()};
    CHECK(ctx && EVP_PKEY_fromdata_init(ctx)>0 && EVP_PKEY_fromdata(ctx,&public_only,EVP_PKEY_PUBLIC_KEY,args)>0);
    CHECK(verify(public_only,msg,sig,n)==1);
    CHECK(verify(public_only,other,sig,n)==0);
    sig[7]^=1;
    CHECK(verify(public_only,msg,sig,n)==0);
    sig[7]^=1;
    EVP_PKEY_free(public_only);
    EVP_PKEY_CTX_free(ctx);
    CHECK(fwrite(sig,1,n,stdout)==n);
    return 0;
}
