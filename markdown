# Body Cam Application - Core Architecture Update & Flowcharts

**Update Date:** December 2024  
**Version:** 2.0  
**Critical Change:** Upload strategy changed from "Night Priority" to "Real-time Queue"

---

## 🔄 Major Update: Real-Time Upload Strategy

### Problems with Old Approach
❌ **Night Priority Upload** → Users may need information within hours, not the next day  
❌ Excessive delay → Impacts decision-making timeliness  
❌ Doesn't match actual workflow → On-site issues require quick access

### New Approach: Intelligent Real-Time Queue Upload

**Core Concept:**
> "Add to queue immediately after recording, continuous background upload, auto-pause during new recordings"

---

## 📊 New Upload Strategy Flowchart

### Flowchart 1: Intelligent Upload Queue Management

```mermaid
flowchart TD
    A[Recording Completed] --> B[Immediately Add to Upload Queue]
    B --> C{Upload Scheduler Starts}
    
    C --> D{Check Device Status}
    
    D --> E{Currently Recording?}
    E -->|Yes| F[Pause All Uploads<br/>Priority: Recording Quality]
    E -->|No| G{Check Network Status}
    
    G --> H{WiFi Available?}
    H -->|Yes| I[Full Speed Upload<br/>Original 1080p]
    H -->|No| J{4G Available + Urgent?}
    J -->|Yes| K[Compressed Upload<br/>720p]
    J -->|No| L[Pause, Wait for Network]
    
    D --> M{Check Battery Status}
    M --> N{Battery Level?}
    N -->|<20%| O[Pause Upload]
    N -->|20-50% + Charging| P[Continue Upload]
    N -->|>50% or Charging| Q[Full Speed Upload]
    
    I --> R[Start S3 Multipart Upload]
    K --> R
    P --> R
    Q --> R
    
    R --> S[Auto 5MB Chunks<br/>Max 2 Files Concurrent<br/>Multi-part Within Each File<br/>Auto Resume Support]
    
    S --> T{Interruption Event?}
    
    T --> U[Interruption Handling Auto]
    U --> V[New Recording Started → Pause Immediately]
    U --> W[Network Disconnected → SDK Saves Progress]
    U --> X[Battery < 20% → Pause Upload]
    U --> Y[App Crash → Resume on Restart]
    
    V --> Z{Resume Upload Triggers}
    W --> Z
    X --> Z
    Y --> Z
    
    Z --> AA[Recording Ends → Resume Queue]
    Z --> AB[Network Restored → Continue Missing Parts]
    Z --> AC[Charger Connected → Full Speed]
    Z --> AD[WiFi Detected → Switch & Accelerate]
    
    AA --> AE[Upload Complete]
    AB --> AE
    AC --> AE
    AD --> AE
    
    AE --> AF[Keep Local File 7 Days<br/>Notify User: Uploaded<br/>Trigger Lambda Processing]
    
    style A fill:#e1f5ff
    style B fill:#ffe1e1
    style R fill:#e1ffe1
    style S fill:#fff4e1
    style AE fill:#e1ffe1
    style AF fill:#e1f5ff
```

---

### Flowchart 2: Concurrent Recording Scenario

```mermaid
gantt
    title Concurrent Recording & Upload Scenario
    dateFormat HH:mm
    axisFormat %H:%M
    
    section Recording
    Recording 1 (30 min)           :r1, 09:00, 30m
    Recording 2 (20 min)           :r2, 09:35, 20m
    Recording 3 (15 min)           :r3, 10:00, 15m
    
    section Upload Queue
    File 1 Added to Queue          :milestone, q1, 09:30, 0m
    File 2 Added to Queue          :milestone, q2, 09:55, 0m
    File 3 Added to Queue          :milestone, q3, 10:15, 0m
    
    section Upload Status
    File 1: Upload (0-30%)         :u1a, 09:30, 5m
    File 1: PAUSED (30%)           :crit, u1b, 09:35, 20m
    File 1: Resume (30-60%)        :u1c, 09:55, 5m
    File 1: PAUSED (60%)           :crit, u1d, 10:00, 15m
    File 1: Resume (60-100%)       :u1e, 10:15, 30m
    File 2: Upload (0-100%)        :u2a, 09:56, 54m
    File 3: Upload (0-100%)        :u3a, 10:30, 60m
```

**Key Timeline Events:**

```
09:00  Recording 1 (30 min) starts
09:30  Recording 1 ends → Added to queue → Upload starts (WiFi)
09:35  Recording 2 starts → Upload PAUSED at 30%
09:55  Recording 2 ends → Upload RESUMES from 30%
10:00  Recording 3 starts → Upload PAUSED at 60%
10:15  Recording 3 ends → Upload RESUMES from 60%
10:45  File 1 complete ✓
10:50  File 2 complete ✓
11:30  File 3 complete ✓
```

**Key Points:**
✅ Upload auto-pauses during recording (ensures recording quality)  
✅ Auto-resumes after recording ends (no user action)  
✅ Resume from checkpoint (no re-upload from 0%)  
✅ Multi-file concurrent upload (faster overall completion)

---

### Flowchart 3: Network Switching Scenario

```mermaid
sequenceDiagram
    participant O as Office WiFi
    participant D as Device
    participant T as Travel (No Network)
    participant S as Site 4G
    participant C as Cloud (AWS S3)
    
    Note over O,D: 09:00 Office (WiFi Available)
    D->>D: Recording 1 Complete → Add to Queue
    D->>C: Start Upload via WiFi (Full Speed)
    Note over D,C: Progress: 20%
    
    Note over O,T: User Leaves Office
    T->>D: Network Disconnected
    D->>D: SDK Auto-Save Progress: 20%
    Note over D: Status: Paused, Waiting for Network
    
    Note over T,S: 10:30 Arrive at Site (4G Available)
    S->>D: 4G Network Detected
    D->>D: Decision: Non-urgent → Don't use 4G
    Note over D: Status: Queued, Display "Waiting for WiFi"
    Note over D: (If marked "Urgent" → Compress & upload via 4G)
    
    Note over S,D: 11:00 On-Site Recording
    D->>D: New Recording Added to Queue
    Note over D: Queue Status:<br/>• File 1: Paused @ 20% (Waiting WiFi)<br/>• File 2: New (Waiting WiFi)
    
    Note over S,O: Return to Office
    O->>D: WiFi Detected
    D->>C: Auto-Resume Upload:<br/>• File 1: 20% → 100% ✓<br/>• File 2: 0% → 100% ✓
    Note over D: Completion Notification: "2 Recordings Uploaded"
```

---

## 🆚 Comparison: Old vs New Approach

| Dimension | Old (Night Priority) | New (Real-time Queue) |
|-----------|---------------------|----------------------|
| **Processing Time** | Max 24-hour delay | Completes within hours |
| **User Need Match** | ❌ Doesn't match quick review needs | ✅ Matches actual workflow |
| **Recording Priority** | May impact recording quality | ✅ Auto-pauses during recording |
| **Network Utilization** | Only uses WiFi at night | ✅ Uses available network anytime |
| **Battery Impact** | ✅ No impact (charging at night) | ⚠️ Needs smart management (>20%) |
| **User Perception** | Available next day | ✅ Available in hours |
| **Implementation Complexity** | Simple | Medium (needs state management) |

**Conclusion:** New approach better matches actual needs - users can review recordings within hours instead of waiting until the next day.

---

## 💡 Core Concept 1: Multi-User Identification Solution Evolution

### Problem Statement
**Scenario:** One site shares 5 devices, 20 workers rotate usage  
**Requirement:** Accurately identify "who recorded what" for accountability and permissions

### Evolution Logic Flowchart

```mermaid
flowchart TD
    A[Problem: How to Identify Users?] --> B{Solution Options}
    
    B --> C[Option A: Phone App<br/>Connect to Device]
    B --> D[Option B: Built-in Device App<br/>Direct Selection]
    
    C --> E[Analysis Option A]
    E --> E1[✅ Pros:<br/>• Users have phones<br/>• Can push notifications]
    E --> E2[❌ Cons:<br/>• Requires Bluetooth pairing<br/>• 10% phone forgotten/dead<br/>• Need to install app<br/>• Battery dependency<br/>• Pairing failure rate]
    E --> E3[Cost: $18,000<br/>Reliability: 90%]
    
    D --> F[Analysis Option B]
    F --> F1[✅ Pros:<br/>• 100% reliable<br/>• Fully offline<br/>• No external dependencies<br/>• Zero hardware cost<br/>• 3-second quick selection]
    F --> F2[❌ Cons:<br/>• Manual selection required<br/>• Depends on user honesty]
    F --> F3[Cost: $5,000<br/>Reliability: 100%]
    
    E3 --> G{Decision Matrix}
    F3 --> G
    
    G --> H[Key Factors Comparison]
    H --> H1[Reliability: 90% vs 100%]
    H --> H2[Deployment: Complex vs Simple]
    H --> H3[UX: Medium vs Simple]
    H --> H4[Cost: Medium vs Zero]
    H --> H5[Failure Rate: Medium vs Very Low]
    H --> H6[Total Score: 3.2/5 vs 4.7/5]
    
    H6 --> I[✅ Final Decision: Option B<br/>Built-in Device App]
    
    I --> J[Decision Rationale]
    J --> J1[1. Shared device: Reliability > Convenience]
    J --> J2[2. MVP: Avoid complex dependencies]
    J --> J3[3. Construction: Phone damage/loss/dead]
    J --> J4[4. 3-sec selection < 30-sec pairing]
    J --> J5[5. Zero deployment cost, backend config]
    
    J --> K[Implementation]
    K --> K1[Admin configures worker list via backend]
    K --> K2[Device downloads list via API]
    K --> K3[User selects name each session - 3 sec]
    K --> K4[Metadata written at recording start]
    K --> K5[Auto-logout after 5 min inactivity]
    
    K5 --> L[Future Evolution Path - Phase 2+]
    L --> L1[If users strongly request convenience:]
    L --> L2[• Add NFC card quick login]
    L --> L3[• Add phone app as optional method]
    L --> L4[• Add voice recognition post-process]
    L --> L5[• Add facial recognition - privacy concerns]
    L --> L6[But keep: Manual selection as 100% reliable base]
    
    style A fill:#e1f5ff
    style I fill:#e1ffe1
    style J fill:#fff4e1
    style K fill:#ffe1f5
```

---

### Detailed Comparison Table

#### Option A: Phone Connects to Device

```
Architecture:
┌──────────┐   Bluetooth   ┌──────────┐   Upload  ┌──────────┐
│ Phone App│ ←──────────→  │ Body Cam │ ────────→ │   AWS    │
│ (Login)  │   WiFi Direct │(Recording)│           │  Cloud   │
└──────────┘               └──────────┘           └──────────┘

Implementation Steps:
1. User downloads phone app (iOS + Android dual platform)
2. First pairing: Scan QR code, Bluetooth pair (30 sec)
3. Daily use: 
   - Open phone app
   - Confirm Bluetooth connection
   - Phone sends user ID to body cam
   - Body cam receives, starts recording

Technical Complexity:
├─ Phone app development: iOS + Android = $10,000
├─ Bluetooth communication protocol: $5,000
├─ Pairing management system: $3,000
└─ Total: $18,000

Pros:
✅ Users have phones (no extra hardware)
✅ Phone app can push notifications
✅ Can add more features (view recordings, search)

Cons:
❌ 10% scenarios: phone forgotten/dead/damaged
❌ Requires dual-platform app development & maintenance
❌ Bluetooth pairing may fail (compatibility, distance)
❌ User must remember to open app
❌ Adds failure points (app crash, OS update incompatibility)
❌ Complex deployment (every user must install & pair)
```

#### Option B: Device Built-in Selection (✅ Final Choice)

```
Architecture:
┌──────────────────┐   Upload  ┌──────────┐
│   Body Cam       │ ────────→ │   AWS    │
│  - Login Select  │           │  Cloud   │
│  - Recording     │           │          │
│  - Upload        │           │          │
└──────────────────┘           └──────────┘

Implementation Steps:
1. Admin configures site workers in backend (2 min)
2. Device auto-downloads list when WiFi connects
3. Daily use:
   - Worker picks up device
   - Taps their name (3 seconds)
   - Immediately starts recording

Technical Complexity:
├─ Android app user selection UI: $2,000
├─ Backend API (user management): $3,000
└─ Total: $5,000

Pros:
✅ 100% reliable (no external dependencies)
✅ Fully offline capable
✅ 3-second quick operation
✅ Zero hardware cost
✅ Zero deployment cost (backend config)
✅ Simple maintenance (single app)
✅ Low failure rate

Cons:
❌ Requires manual selection (3-second operation)
❌ Depends on user honesty (can verify via video audit)
```

---

## 💡 Core Concept 2: Upload Quality Assurance Architecture

### Objectives
1. **Upload Success Rate >95%** - Reduce failed retries
2. **Data Integrity 100%** - No file corruption
3. **Optimal Network Use** - Resume from checkpoint, no bandwidth waste
4. **Minimize Rework** - Auto-handle common failures

### Architecture Flowchart

```mermaid
flowchart TD
    A[Layer 1: Local Storage & Validation] --> A1[Recording Complete → Write to local storage]
    A1 --> A2[Generate checksum - MD5/SHA256]
    A2 --> A3[Save to SQLite database:<br/>• file_path<br/>• checksum<br/>• file_size<br/>• metadata user, timestamp<br/>• upload_status: pending]
    A3 --> A4[✅ Local data integrity guaranteed]
    
    A4 --> B[Layer 2: Intelligent Upload Scheduler]
    B --> B1[Pre-upload checks:<br/>• File existence validation<br/>• Checksum integrity validation<br/>• Device status battery, network, recording<br/>• Pass → Enter upload queue]
    B1 --> B2[Queue management:<br/>• Priority sorting urgent > time order<br/>• Concurrency control max 2 files<br/>• Recording detection pause all uploads<br/>• State persistence survives app restart]
    B2 --> B3[✅ Smart scheduling avoids conflicts]
    
    B3 --> C[Layer 3: AWS S3 Multipart Upload]
    C --> C1[Step 1: InitiateMultipartUpload<br/>↓ Get UploadId]
    C1 --> C2[Step 2: Split file 5MB/part<br/>1.2GB file → 240 parts]
    C2 --> C3[Step 3: Concurrent upload parts<br/>Thread1-4 upload Part 1-4, 5-8...]
    C3 --> C4[Step 4: Validate each Part<br/>• S3 returns ETag Part MD5<br/>• SDK validates ETag correctness<br/>• Fail → Retry only that Part]
    C4 --> C5[Step 5: CompleteMultipartUpload<br/>• All Parts done → S3 auto-merge<br/>• Validate final file integrity]
    C5 --> C6[✅ Multipart + auto-validate + resume]
    
    C6 --> D[Layer 4: Resume Mechanism]
    D --> D1[Scenario: Network interrupt, app crash, shutdown]
    D1 --> D2[SDK auto-saves:<br/>• UploadId S3 session ID<br/>• Completed Part list 1-50, 53-100 done<br/>• Each Part ETag]
    D2 --> D3[Resume upload:<br/>1. Check local for incomplete UploadId<br/>2. Call S3 ListParts API query uploaded<br/>3. Compare local records, determine missing<br/>4. Upload only missing Parts 51-52, 101-240<br/>5. All done → CompleteMultipartUpload]
    D3 --> D4[Example:<br/>Done: ▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░ 50%<br/>After interrupt: same<br/>After resume: ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ only upload last 50%]
    D4 --> D5[✅ Never restart from 0, saves time & bandwidth]
    
    D5 --> E[Layer 5: Retry Strategy]
    E --> E1[Failure classification:<br/><br/>A. Network temporary failure timeout<br/>→ Exponential backoff retry<br/>5s → 10s → 30s → 1min → give up<br/><br/>B. Server error 500, 503<br/>→ AWS SDK auto-retry 3 times<br/><br/>C. Client error 401, 403, 404<br/>→ Don't retry, log, notify admin<br/><br/>D. Disk full<br/>→ Clean uploaded files, retry<br/><br/>E. Low battery<br/>→ Pause upload, wait for charging]
    E1 --> E2[✅ Smart retry, avoid invalid rework]
    
    E2 --> F[Layer 6: End-to-End Validation]
    F --> F1[After upload complete:<br/>1. Local calculate file MD5: abc123def456<br/>2. S3 returns ETag entire file MD5<br/>3. Compare: Local MD5 == S3 ETag?<br/>├─ Yes → Upload success ✓<br/>└─ No → Delete S3 file, re-upload]
    F1 --> F2[Database update:<br/>UPDATE recordings SET<br/>upload_status = completed<br/>s3_key = recordings/...<br/>s3_etag = abc123...<br/>uploaded_at = NOW]
    F2 --> F3[Trigger subsequent processing:<br/>• Send SNS notification → Lambda<br/>• Local file mark cleanable 7 days later]
    F3 --> F4[✅ 100% data integrity guarantee]
    
    F4 --> G[Layer 7: Monitoring & Alerts]
    G --> G1[Real-time metrics:<br/>• Upload success rate target >95%<br/>• Average upload time<br/>• Failure reason distribution<br/>• Retry count statistics<br/>• Queue backlog count]
    G1 --> G2[Alert triggers:<br/>• Success rate <90% → Email alert<br/>• Single file retry >5 → Manual check<br/>• Queue backlog >20 → Network issue<br/>• S3 5xx errors → AWS service issue]
    G2 --> G3[User interface display:<br/>📤 Upload Status<br/>✓ File1 Complete<br/>↻ File2 Uploading 45%<br/>⏸ File3 Waiting for network<br/>⚠️ File4 Upload failed retrying]
    G3 --> G4[✅ Transparent status, timely issue detection]
    
    style A fill:#e1f5ff
    style B fill:#ffe1e1
    style C fill:#e1ffe1
    style D fill:#fff4e1
    style E fill:#ffe1f5
    style F fill:#e1f5ff
    style G fill:#f0f0f0
```

---

### Quality Assurance Effectiveness Table

| Assurance Mechanism | Problem Solved | Effectiveness Metric |
|---------------------|----------------|---------------------|
| **Local Validation** | File corruption, data loss | 100% integrity |
| **Smart Scheduling** | Conflicts, resource competition | No recording impact |
| **Multipart Upload** | Large file upload failure | 1.2GB reliable upload |
| **Resume Upload** | Network interrupt wastes bandwidth | Only upload missing parts, save 80%+ |
| **Retry Strategy** | Temporary failures cause failure | Success rate from 70% to 95%+ |
| **End-to-End Validation** | Silent data corruption | 100% detect corrupted files |
| **Monitoring & Alerts** | Late problem discovery | Real-time detection, quick response |

---

### Rework Rate Comparison

```mermaid
graph LR
    subgraph Without Quality Assurance
        A1[100 Upload Attempts] --> B1[Network interrupts: 15]
        A1 --> B2[File corruption: 2]
        A1 --> B3[Timeout failures: 8]
        A1 --> B4[Success: 75]
        B1 --> C1[❌ Re-upload from 0]
        B2 --> C2[❌ Delete & re-record]
        B3 --> C3[❌ Re-upload from 0]
        C1 --> D1[Rework Rate: 25%]
        C2 --> D1
        C3 --> D1
    end
    
    subgraph With Quality Assurance
        A2[100 Upload Attempts] --> E1[Network interrupts: 15]
        A2 --> E2[File corruption: 2]
        A2 --> E3[Timeout failures: 8]
        A2 --> E4[Success: 97]
        E1 --> F1[✅ Resume upload continue]
        E2 --> F2[✅ Local validation early detection]
        E3 --> F3[✅ Auto-retry parts]
        F1 --> G1[Rework Rate: 3%]
        F2 --> G1
        F3 --> G1
    end
    
    D1 --> H[Savings:<br/>• Bandwidth: 80%+<br/>• Time: 90%+<br/>• Manual intervention: 25% → 3%]
    G1 --> H
    
    style A1 fill:#ffe1e1
    style A2 fill:#e1ffe1
    style D1 fill:#ffe1e1
    style G1 fill:#e1ffe1
    style H fill:#fff4e1
```

---

## 📊 Summary Comparison Tables

### Upload Strategy

| Dimension | Old (Night) | New (Real-time Queue) |
|-----------|------------|----------------------|
| Available Time | 24 hours | 2-4 hours |
| User Experience | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Battery Impact | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| Implementation Complexity | ⭐⭐ | ⭐⭐⭐⭐ |
| Meets Requirements | ❌ | ✅ |

### User Identification

| Dimension | Phone Connection | Device Built-in |
|-----------|-----------------|----------------|
| Reliability | ⭐⭐⭐⭐ (90%) | ⭐⭐⭐⭐⭐ (100%) |
| Deployment Difficulty | ⭐⭐ (Complex) | ⭐⭐⭐⭐⭐ (Simple) |
| Maintenance Cost | ⭐⭐ (Dual platform) | ⭐⭐⭐⭐⭐ (Single platform) |
| User Experience | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| Development Cost | $18K | $5K |

### Upload Quality

| Assurance Layer | Purpose | Effectiveness |
|----------------|---------|--------------|
| Local Validation | Data integrity | 100% |
| Smart Scheduling | Avoid conflicts | Recording priority |
| Multipart Upload | Large file reliability | >95% |
| Resume Upload | Save bandwidth & time | 80%+ |
| Retry Strategy | Improve success rate | 95%+ |
| End-to-End Validation | Final guarantee | 100% |
| Monitoring & Alerts | Timely detection | Real-time |

---

## 🎯 Key Technical Implementation - Code Snippet

### Intelligent Upload Queue Management

```kotlin
class SmartUploadQueue(context: Context) {
    
    private val queue = PriorityQueue<UploadTask>(compareBy { it.priority })
    private val activeUploads = mutableMapOf<String, TransferObserver>()
    private val maxConcurrent = 2
    
    fun onRecordingComplete(recording: Recording) {
        // Immediately add to queue (don't wait for night)
        val task = UploadTask(
            recording = recording,
            priority = if (recording.isUrgent) 1 else 2,
            addedAt = System.currentTimeMillis()
        )
        queue.offer(task)
        
        // Immediately try to process
        processQueue()
    }
    
    private fun processQueue() {
        // Check if currently recording
        if (RecordingManager.isRecording()) {
            pauseAllUploads()
            return
        }
        
        // Check concurrency limit
        if (activeUploads.size >= maxConcurrent) {
            return
        }
        
        // Check network and battery
        if (!canUploadNow()) {
            return
        }
        
        // Get highest priority task
        val task = queue.poll() ?: return
        
        // Start upload
        startUpload(task)
    }
    
    private fun canUploadNow(): Boolean {
        val battery = getBatteryLevel()
        val network = getNetworkType()
        
        return when {
            battery < 20 -> false
            network == NetworkType.WIFI -> true
            network == NetworkType.MOBILE_4G && task.isUrgent -> true
            else -> false
        }
    }
    
    private fun startUpload(task: UploadTask) {
        val observer = transferUtility.upload(
            bucketName = "bodycam-videos",
            key = generateS3Key(task.recording),
            file = task.recording.file
        )
        
        activeUploads[task.recording.id] = observer
        
        observer.setTransferListener(object : TransferListener {
            override fun onStateChanged(id: Int, state: TransferState) {
                when (state) {
                    TransferState.COMPLETED -> {
                        activeUploads.remove(task.recording.id)
                        processQueue() // Continue with next
                    }
                    TransferState.FAILED -> {
                        handleUploadFailure(task)
                    }
                }
            }
        })
    }
}
```

---

## 📈 Visual Summary Diagram

```mermaid
graph TB
    subgraph Update 1: Upload Strategy
        A1[Old: Night Priority] -->|Problem: 24h delay| A2[New: Real-time Queue]
        A2 --> A3[✅ Available in hours]
        A2 --> A4[✅ Auto-pause during recording]
        A2 --> A5[✅ Resume from checkpoint]
    end
    
    subgraph Update 2: User ID
        B1[Option A: Phone] -->|Complex| B3[❌ Rejected]
        B2[Option B: Built-in] -->|Simple| B4[✅ Selected]
        B4 --> B5[100% Reliable]
        B4 --> B6[$5K vs $18K]
        B4 --> B7[Zero deployment cost]
    end
    
    subgraph Update 3: Quality Assurance
        C1[7 Quality Layers] --> C2[Local Validation]
        C1 --> C3[Smart Scheduling]
        C1 --> C4[Multipart Upload]
        C1 --> C5[Resume Mechanism]
        C1 --> C6[Retry Strategy]
        C1 --> C7[E2E Validation]
        C1 --> C8[Monitoring]
        C2 --> C9[95%+ Success Rate]
        C3 --> C9
        C4 --> C9
        C5 --> C9
        C6 --> C9
        C7 --> C9
        C8 --> C9
    end
    
    style A2 fill:#e1ffe1
    style B4 fill:#e1ffe1
    style C9 fill:#e1ffe1
```

---

**Document End**

This updated document can be used alongside the complete documentation package, highlighting:
1. New real-time upload strategy
2. User identification solution decision logic
3. Complete upload quality assurance architecture

All flowcharts are now in Mermaid format for better visualization in modern markdown viewers.
