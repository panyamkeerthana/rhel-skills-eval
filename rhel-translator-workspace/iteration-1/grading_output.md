# RHEL Translator Skill File Improvement Recommendations

## Executive Summary

Analysis of 19 evaluations shows skill file provides **strong value** preventing critical translation errors:
- Third-party repository recommendations when native solutions exist
- Deprecated tool usage (virt-manager, Xorg, standalone VDO)
- Unsupported tool recommendations (podman-compose)
- Version-specific guidance errors

**Critical Advantages** (prevented major errors):
- **app-streams-php**: Stopped Remi repo recommendation (AppStream has PHP 8.2)
- **xorg-wayland**: Stopped Xorg install attempt (removed in RHEL 10)
- **containers**: Clarified podman-compose unsupported

**Similar Performance** (both correct):
- Well-known translations: Apache paths, syslog paths, firewall-cmd, nmcli

---

## Critical Improvements

### 1. Add "Third-Party Repository Avoidance" Section (PRIORITY: CRITICAL)

**Issue**: Eval 2 - without_skill recommended Remi when native AppStream has PHP 8.2

**Add to skill file:**
```markdown
## Third-Party Repository Avoidance

**Critical**: Check RHEL native mechanisms before recommending third-party repos.

### Common Third-Party Repos to AVOID (when alternatives exist)
| Third-Party | Native Alternative | Notes |
|-------------|-------------------|-------|
| Remi (PHP) | AppStream modules | dnf module enable php:8.2 |
| EPEL (when unnecessary) | Check BaseOS/AppStream first | Only for genuinely unavailable packages |
| Docker CE repo | Podman (native) | Docker not shipped/supported |

### Decision Flow for Multi-Version Software
1. User asks for specific version (e.g., "PHP 8.2")
2. **First**: Check dnf module list <package>
3. If exists → Use dnf module enable <package>:<version>
4. If not → Check if later RHEL version has it
5. **Only if genuinely unavailable** → Consider third-party with caveats

### Common AppStream Packages
- PHP: 8.0, 8.1, 8.2 (varies by RHEL version)
- Python: 3.8, 3.9, 3.11, 3.12
- Node.js, Ruby, PostgreSQL, MariaDB/MySQL
```

### 2. Add Version-Specific Deprecation Table (PRIORITY: HIGH)

**Issue**: Multiple evals showed gaps tracking what was removed when

**Add to skill file:**
```markdown
## Deprecations and Removals by RHEL Version

### RHEL 10
| Removed/Changed | Alternative |
|----------------|-------------|
| Xorg server | XWayland (transparent X11 support) |
| ifcfg network format | keyfile format (NetworkManager only) |
| Standalone vdo commands | LVM-VDO (lvcreate --type vdo) |
| rhel-drivers | Available in 10.1+ only (GPU drivers) |

### RHEL 9
| Deprecated | Alternative |
|-----------|-------------|
| virt-manager GUI | Web console (cockpit-machines) |
| podman generate systemd | Quadlet (.container files) |
| Standalone VDO | LVM-VDO |
| authconfig | authselect |

### RHEL 8+
| Removed | Alternative |
|---------|-------------|
| ntpdate | chronyc makestep / chronyd -q |
| Docker | Podman |
```

### 3. Add Container Ecosystem Clarity (PRIORITY: HIGH)

**Issue**: Eval 3 - confusion around docker-compose alternatives

**Add to skill file:**
```markdown
## Container Ecosystem: Supported vs NOT Supported

### Supported on RHEL
- Podman (container engine)
- Buildah, Skopeo
- Quadlet (systemd-native, RHEL 9+)
- podman play kube (Kubernetes YAML)

### NOT Supported / NOT Shipped
- Docker Engine → Use Podman
- docker-compose → No direct equivalent
  - Option 1: podman play kube (needs K8s YAML, not docker-compose syntax)
  - Option 2: Quadlet (needs .container files, not docker-compose syntax)
  - Requires manual conversion
- podman-compose → Community tool, NOT shipped/supported by Red Hat
- podman generate systemd → Deprecated RHEL 9+, use Quadlet

### Auto-start Pattern
Docker: restart: always in docker-compose.yml
RHEL: Quadlet .container file in /etc/containers/systemd/
```

---

## Translation Mapping Additions

### 4. File Path Translations
```markdown
| Debian/Ubuntu | RHEL | Notes |
|---------------|------|-------|
| /var/log/syslog | /var/log/messages | System logs |
| /var/log/auth.log | /var/log/secure | Auth logs |
| /etc/network/interfaces | nmcli (RHEL 10) or /etc/sysconfig/network-scripts/ (RHEL 8-9) | Network config |
| /etc/apache2/ | /etc/httpd/ | Apache config |
| /etc/systemd/timesyncd.conf | /etc/chrony.conf | NTP (different daemon) |
```

### 5. Package Name Translations
```markdown
| Debian/Ubuntu | RHEL | Notes |
|---------------|------|-------|
| apache2 | httpd | Apache HTTP Server |
| docker.io | podman | Use Podman instead |
| ntp | chrony | NTP daemon |
| build-essential | @development-tools | Compiler toolchain |
| python3-pip | python3-pip | Enable CodeReady Builder first |
```

### 6. Service Name Translations
```markdown
| Debian/Ubuntu | RHEL | Notes |
|---------------|------|-------|
| apache2 | httpd | Apache service |
| ntp | chronyd | NTP service |
| docker | podman | No daemon for Podman |
| systemd-timesyncd | chronyd | Time sync |
| ufw | firewalld | Firewall |
```

---

## Additional Enhancements

### 7. Add Terminology Precision
```markdown
## User-Facing Terminology

| Upstream/Technical | Prefer | Context |
|-------------------|--------|---------|
| Cockpit | web console / RHEL web console | "Install with cockpit package" |
| Docker | Podman | Don't over-explain history unless asked |

Rationale: Follow Red Hat documentation patterns
```

### 8. Add "When to Ask About Version"
```markdown
## Version Detection Strategy

### Always Detect For:
- Network config (RHEL 10 keyfile-only vs 8-9 ifcfg)
- GPU drivers (rhel-drivers only 10.1+)
- X11/Xorg (removed RHEL 10)
- VDO (standalone vs LVM-VDO)
- Container auto-start (Quadlet in RHEL 9+)

### Usually Doesn't Matter:
- Basic package install, firewall, service management, logs

### Detection:
cat /etc/redhat-release or MCP get_system_information
```

### 9. Add "Avoiding Over-Translation"
```markdown
## Don't Over-Translate

### Same Across Distributions (Don't Explain)
- Basic shell commands (ls, grep, awk)
- Standard locations (/etc/passwd, /home)
- Common protocols (SSH, HTTP)

### RHEL-Specific (Provide Translation)
- Package managers (apt→dnf)
- Firewall (ufw→firewall-cmd)
- Container engines (docker→podman)
- Config locations (/etc/apache2→/etc/httpd)
```
