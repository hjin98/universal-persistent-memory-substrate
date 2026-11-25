/* Linux cgroup v2 hooks. Kernel-owned socket and address checks precede egress. */
#include <linux/bpf.h>
#include <linux/in.h>
#include <linux/types.h>

#define SECTION(name) __attribute__((section(name), used))
#define FIELD(name, value) int (*name)[value]
#define TYPE(name, value) typeof(value) *name

struct endpoint {
    __u32 family;                 /* native endian AF_INET or AF_INET6 */
    __u32 port;                   /* sockaddr's network-endian port in a u32 */
    __u32 address[4];             /* raw network-order address bytes */
};

struct {
    FIELD(type, BPF_MAP_TYPE_HASH);
    FIELD(max_entries, 128);
    TYPE(key, struct endpoint);
    TYPE(value, __u8);
} allowed SECTION(".maps");

struct {
    FIELD(type, BPF_MAP_TYPE_ARRAY);
    FIELD(max_entries, 1);
    TYPE(key, __u32);
    TYPE(value, __u64);
} denied SECTION(".maps");

static void *(*map_lookup)(void *, const void *) = (void *) BPF_FUNC_map_lookup_elem;

static __always_inline int reject(void) {
    __u32 index = 0;
    __u64 *count = map_lookup(&denied, &index);
    if (count)
        __sync_fetch_and_add(count, 1);
    return 0;
}

SECTION("cgroup/sock_create")
int sock_create(struct bpf_sock *socket) {
    return socket->type == 1 && socket->protocol == IPPROTO_TCP ? 1 : reject();
}

SECTION("cgroup/connect4")
int connect4(struct bpf_sock_addr *address) {
    struct endpoint key = {.family = 2, .port = address->user_port, .address = {address->user_ip4}};
    return address->protocol == IPPROTO_TCP && map_lookup(&allowed, &key) ? 1 : reject();
}

SECTION("cgroup/connect6")
int connect6(struct bpf_sock_addr *address) {
    struct endpoint key = {.family = 10, .port = address->user_port,
                           .address = {address->user_ip6[0], address->user_ip6[1],
                                       address->user_ip6[2], address->user_ip6[3]}};
    return address->protocol == IPPROTO_TCP && map_lookup(&allowed, &key) ? 1 : reject();
}

SECTION("cgroup/sendmsg4")
int sendmsg4(struct bpf_sock_addr *address) {
    return reject();
}

SECTION("cgroup/sendmsg6")
int sendmsg6(struct bpf_sock_addr *address) {
    return reject();
}

SECTION("cgroup/bind4")
int bind4(struct bpf_sock_addr *address) {
    return reject();
}

SECTION("cgroup/bind6")
int bind6(struct bpf_sock_addr *address) {
    return reject();
}

char program_license[] SECTION("license") = "GPL";

static long (*load_network)(struct __sk_buff *, __u32, void *, __u32, __u32) =
    (void *) BPF_FUNC_skb_load_bytes_relative;

SECTION("cgroup_skb/egress")
int egress(struct __sk_buff *packet) {
    __u8 kind;
    struct endpoint key = {};
    if (load_network(packet, 0, &kind, sizeof(kind), BPF_HDR_START_NET))
        return reject();
    if ((kind >> 4) == 4) {
        __u8 header[24];
        if (kind != 0x45 || load_network(packet, 0, header, sizeof(header), BPF_HDR_START_NET)
            || header[9] != IPPROTO_TCP || (header[6] & 0x3f) || header[7])
            return reject();
        key.family = 2;
        __builtin_memcpy(key.address, &header[16], 4);
        __builtin_memcpy(&key.port, &header[22], 2);
    } else if ((kind >> 4) == 6) {
        __u8 header[44];
        if (load_network(packet, 0, header, sizeof(header), BPF_HDR_START_NET) || header[6] != IPPROTO_TCP)
            return reject();
        key.family = 10;
        __builtin_memcpy(key.address, &header[24], 16);
        __builtin_memcpy(&key.port, &header[42], 2);
    } else {
        return reject();
    }
    return map_lookup(&allowed, &key) ? 1 : reject();
}
