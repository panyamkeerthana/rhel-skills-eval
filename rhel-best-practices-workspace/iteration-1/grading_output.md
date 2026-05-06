# RHEL Best Practices Skill File Improvement Recommendations

## Executive Summary

Analysis of 14 evaluations shows **+8.3 point average advantage** (86.6 vs 78.3). Skill file excels at providing structure and RHEL-specific workflows but falls short on specific technical details (command flags, verification steps).

**Performance:**
- Strong advantage (+10+): diagnostic-triage (+25), remediation-approach (+25), sosreport (+13), lightspeed (+13)
- Moderate (+5-9): subscription (+7), openscap (+6), selinux (+4)
- Slight (+2-4): 5 evaluations
- Underperformed: kpatch (-6), kdump (-3)

---

## Critical Fixes (Immediate Action Required)

### 1. Fix OpenSCAP Command Syntax (Lines 400-403)
**Issue**: Both responses used wrong flag (--results instead of --results-arf)
```bash
# Current (WRONG):
--results results.xml

# Fix to:
sudo oscap xccdf eval \
  --profile xccdf_org.ssgproject.content_profile_cis \
  --results-arf /tmp/scan-results.xml \
  --report /tmp/scan-report.html \
  /usr/share/xml/scap/ssg/content/ssg-rhel9-ds.xml
```
Add: "ARF (Asset Reporting Format) required for Hybrid Cloud Console integration"

### 2. Add sosreport Upload Options (After Line 298)
```bash
sudo sos report --upload                    # Upload during generation
sudo sos upload /var/tmp/sosreport-*.tar.xz # Upload existing report
```

### 3. Complete Diagnostic Triage Network Step (Lines 232-235)
Insert missing step 3 between resource pressure and time sync:
```bash
3. Network connectivity:
   ip link show                    # Interface status
   ip addr show                    # IP addresses
   ss -tuln                        # Listening ports
   firewall-cmd --list-all        # Firewall rules
```

### 4. Emphasize Time Sync Earlier (Line 235-236)
```markdown
4. **Time synchronization** — chronyc tracking
   **Critical**: Clock skew causes Kerberos failures, TLS errors, subscription issues
   If offset > 100ms: sudo chronyc makestep
```

---

## High-Priority Additions

### 5. SELinux: Add Examples (Lines 87-146)
```markdown
**Example audit2why output:**
type=AVC msg=audit(...): avc: denied { name_bind } for pid=1234 comm="httpd"
Was caused by: Missing type enforcement (TE) allow rule.

**Common port types:**
- http_port_t → Web services
- http_cache_port_t → Proxies
- mysqld_port_t → MySQL/MariaDB

**Verify fix:**
sudo semanage port -l | grep <port>
# Test application can bind
```

### 6. kdump: Add Version Detection + Enterprise Context (After Line 151)
```markdown
**Version detection (if unknown):**
- MCP available: Use get_system_information → os_version
- MCP unavailable: cat /etc/redhat-release
- User cannot run commands: Ask version

**For production systems:**
1. Collect sosreport + vmcore: sudo sos report --batch
2. Attach both to support case
```

### 7. kpatch: Add Eligibility Verification (After Line 211)
```markdown
**Verify kpatch availability:**
1. Check RHEL/kernel: cat /etc/redhat-release && uname -r
2. Check CVE RHSA at https://access.redhat.com/security/security-updates/
3. Look for "Live Patch" or "kpatch" mention
4. If absent, kpatch unavailable for this CVE

**Limitations:**
- Latest minor release kernel only
- Extended Update Support (EUS) extends coverage
- SystemTap/kprobe conflict
```

### 8. Subscription: Expand SSL Troubleshooting (Line 265)
```markdown
**SSL/certificate errors:**
- Clock skew: timedatectl status → sudo chronyc makestep
- Corrupted certs: sudo dnf reinstall subscription-manager-rhsm-certificates
- Logs: /var/log/rhsm/rhsm.log
```

### 9. FIPS RHEL 10: Add Installation Methods (After Line 381)
```markdown
**For already-installed RHEL 10:**
Must reinstall with fips=1 kernel parameter:
- Anaconda: Press Tab at boot, append fips=1
- Kickstart: Add fips --enable
- Image Builder: Use --enable-fips

**RHEL 9→10 migration:**
FIPS status does NOT carry forward. Fresh install required.
```

### 10. Lightspeed: Strengthen Capabilities (Lines 436-442)
```markdown
**If system is registered:**
View data on Hybrid Cloud Console (console.redhat.com):
- **Advisor** — Proactive recommendations
- **Vulnerability** — CVE exposure analysis  
- **Compliance** — OpenSCAP policy adherence
- **Patch** — Applicable errata and updates
Additionally: Drift analysis for configuration variance
```

### 11. Satellite: Add Operational Details (Lines 454-471)
```markdown
**For disconnected environments:**
1. Deploy Satellite with periodic internet access
2. Satellite syncs RHEL repos from CDN
3. Systems register via activation keys:
   sudo subscription-manager register --activationkey=<key> --org=<org-id>
4. Clients receive updates from Satellite, not internet
```

### 12. Automation: Clarify Pre-installation (Line 68)
```markdown
Every RHEL system comes with ansible-core pre-installed.
Install rhel-system-roles: sudo dnf install rhel-system-roles

**When to recommend:**
- Managing 10+ servers
- Need consistency/auditability

**ansible-core vs AAP:**
- Small (1-20 servers): ansible-core + RHEL System Roles
- Large (50+ servers): AAP for RBAC, workflows, audit
```

### 13. PCP: Add Concrete Examples (Lines 338-341)
```markdown
**Data retention:** 14 days in /var/log/pcp/pmlogger/$(hostname)/
**Verify:** systemctl status pmlogger

**Reviewing historical:**
# Example: May 3, 2026 at 2:30 PM
pmrep -a /var/log/pcp/pmlogger/$(hostname)/20260503.14.30 :sar-u

**SAR compatibility:** :sar-u provides familiar sar format
```