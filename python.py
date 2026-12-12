
#!/usr/bin/env python3
from pathlib import Path

ROOT = Path(".")
CHANGES = {
    "src/socket_routes.h": [
        (
            "struct md_socket_route { char source[108], destination[108]; int abstract, resources; };",
            "struct md_socket_route { char source[108], destination[108]; int abstract, resources, native_path; };"
        ),
    ],
    "src/socket_routes.c": [
        (
'''    return md_equal(option,"--socket-path") || md_equal(option,"--socket-abstract")
        || md_equal(option,"--socket-resource-path") || md_equal(option,"--socket-resource-abstract");''',
'''    return md_equal(option,"--socket-path") || md_equal(option,"--socket-abstract")
        || md_equal(option,"--socket-resource-path") || md_equal(option,"--socket-resource-abstract")
        || md_equal(option,"--socket-host-path");'''
        ),
        (
'''    return route->resources ? (route->abstract ? "--socket-resource-abstract" : "--socket-resource-path")
        : (route->abstract ? "--socket-abstract" : "--socket-path");''',
'''    if (route->native_path) return "--socket-host-path";
    return route->resources ? (route->abstract ? "--socket-resource-abstract" : "--socket-resource-path")
        : (route->abstract ? "--socket-abstract" : "--socket-path");'''
        ),
        (
'''    int abstract = md_equal(option, "--socket-abstract") || md_equal(option,"--socket-resource-abstract");
    if (!md_socket_route_option_valid(option)) return -EINVAL;''',
'''    int native_path = md_equal(option, "--socket-host-path");
    int abstract = md_equal(option, "--socket-abstract") || md_equal(option,"--socket-resource-abstract");
    if (!md_socket_route_option_valid(option)) return -EINVAL;'''
        ),
        (
'''        if (routes->entries[i].abstract == abstract && md_equal(routes->entries[i].source, source)) return -EEXIST;''',
'''        if (routes->entries[i].abstract == abstract
                && routes->entries[i].native_path == native_path
                && md_equal(routes->entries[i].source, source)) return -EEXIST;'''
        ),
        (
'''    route->abstract = abstract;
    route->resources=md_equal(option,"--socket-resource-path") || md_equal(option,"--socket-resource-abstract");
    return 0;''',
'''    route->abstract = abstract;
    route->resources=md_equal(option,"--socket-resource-path") || md_equal(option,"--socket-resource-abstract");
    route->native_path = native_path;
    return 0;'''
        ),
        (
'''        if (route->abstract != abstract || md_length(route->source) != bytes) continue;''',
'''        if (route->abstract != abstract || md_length(route->source) != bytes) continue;'''
        ),
        (
'''        size_t n = md_length(route->destination);
        memset(address->sun_path, 0, sizeof(address->sun_path));
        memcpy(address->sun_path + 1, route->destination, n);
        *length = (unsigned)(prefix + 1 + n);
        return route->resources ? 2 : 1;''',
'''        size_t n = md_length(route->destination);
        memset(address->sun_path, 0, sizeof(address->sun_path));
        if (route->native_path) {
            memcpy(address->sun_path, route->destination, n + 1);
            *length = (unsigned)(prefix + n + 1);
            return 3;
        }
        memcpy(address->sun_path + 1, route->destination, n);
        *length = (unsigned)(prefix + 1 + n);
        return route->resources ? 2 : 1;'''
        ),
    ],
    "include/shroot.h": [
        (
'''enum shroot_socket_kind { SHROOT_SOCKET_PATH, SHROOT_SOCKET_ABSTRACT,
    SHROOT_SOCKET_RESOURCE_PATH, SHROOT_SOCKET_RESOURCE_ABSTRACT };''',
'''enum shroot_socket_kind { SHROOT_SOCKET_PATH, SHROOT_SOCKET_ABSTRACT,
    SHROOT_SOCKET_RESOURCE_PATH, SHROOT_SOCKET_RESOURCE_ABSTRACT, SHROOT_SOCKET_HOST_PATH };'''
        ),
    ],
    "src/client_operations.c": [
        (
'''        const char *names[] = {"--socket-path", "--socket-abstract", "--socket-resource-path", "--socket-resource-abstract"};
        if (route->kind < SHROOT_SOCKET_PATH || route->kind > SHROOT_SOCKET_RESOURCE_ABSTRACT) { args.error = -EINVAL; break; }''',
'''        const char *names[] = {"--socket-path", "--socket-abstract", "--socket-resource-path",
            "--socket-resource-abstract", "--socket-host-path"};
        if (route->kind < SHROOT_SOCKET_PATH || route->kind > SHROOT_SOCKET_HOST_PATH) { args.error = -EINVAL; break; }'''
        ),
    ],
}

def patch_file(name, replacements):
    path = ROOT / name
    content = path.read_text()
    original = content

    for old, new in replacements:
        if new in content:
            continue
        if old not in content:
            raise RuntimeError(f"Patch context not found: {name}\n{old[:160]}")
        content = content.replace(old, new, 1)

    if content != original:
        path.write_text(content)
        print("[PATCHED]", name)
    else:
        print("[OK]", name, "(already patched)")

def main():
    for name, replacements in CHANGES.items():
        patch_file(name, replacements)

    print("\nPatch applied. Review with: git diff --check && git diff")

if __name__ == "__main__":
    main()
