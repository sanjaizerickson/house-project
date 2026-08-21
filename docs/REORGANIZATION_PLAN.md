# Repository Reorganization Plan

## Current Status
- Production: Render + Streamlit Cloud (working)
- Files: Messy in root directory
- Lambda files: In .gitignore (local only)

## Proposed Structure

### Phase 1: Documentation & Lambda (Safe - No Breaking Changes)

```
house-project/
├─ docs/                        ✅ Already done
│  ├─ PROJECT_FLOW.md
│  ├─ LEARNING_ROADMAP.md
│  └─ AWS_LAMBDA_GUIDE.md
│
├─ lambda/                      🔄 Reorganize
│  ├─ Dockerfile.lambda
│  ├─ lambda_handler.py
│  ├─ requirements-lambda.txt
│  └─ README.md
│
└─ ... (production files stay in root)
```

**Actions:**
1. ✅ Move Lambda files to lambda/ folder
2. ✅ Remove Lambda files from .gitignore
3. ✅ Add lambda/README.md explaining usage
4. ✅ Push to GitHub (safe - doesn't affect production)

**Risk:** None - Lambda files not used in production

---

### Phase 2: Local Development Docker (Safe - No Breaking Changes)

```
house-project/
├─ docker/
│  ├─ local/
│  │  ├─ Dockerfile.api
│  │  ├─ Dockerfile.streamlit
│  │  └─ docker-compose.yml
│  └─ README.md
│
├─ Dockerfile                   ← Keep for Render
└─ ... (production files stay in root)
```

**Actions:**
1. ✅ Create docker/local/ folder
2. ✅ Move Dockerfile.api → docker/local/
3. ✅ Move Dockerfile.streamlit → docker/local/
4. ✅ Move docker-compose.yml → docker/local/
5. ✅ Update docker-compose.yml paths:
   ```yaml
   context: ../..
   dockerfile: docker/local/Dockerfile.api
   ```
6. ✅ Add docker/README.md
7. ✅ Keep root Dockerfile (Render uses this)

**Risk:** Low - Only affects local development
**Test:** Run `docker-compose up` from docker/local/

---

### Phase 3: Source Code Organization (⚠️ Requires Updates)

```
house-project/
├─ src/
│  ├─ api.py
│  ├─ app.py
│  └─ train.py
│
├─ data/
│  ├─ new_data.csv
│  └─ model.pkl
│
├─ Dockerfile                   ← Update to reference src/
├─ requirements.txt
└─ ...
```

**Actions:**
1. ⚠️ Create src/ folder
2. ⚠️ Move api.py, app.py, train.py to src/
3. ⚠️ Create data/ folder
4. ⚠️ Move model.pkl, new_data.csv to data/
5. ⚠️ Update Dockerfile:
   ```dockerfile
   COPY src/api.py ./api.py
   COPY data/model.pkl ./model.pkl
   ```
6. ⚠️ Update GitHub Actions (.github/workflows/deploy.yml):
   ```yaml
   test -f src/api.py
   test -f data/model.pkl
   ```
7. ⚠️ Update imports if needed
8. ⚠️ Test locally before pushing

**Risk:** Medium - Can break Render deployment
**Mitigation:**
- Test in local Docker first
- Keep backup of working files
- Can rollback if deploy fails

---

## Alternative: Keep Production Simple

**Recommended for your use case:**

```
house-project/
├─ api.py                       ← Keep (Render production)
├─ model.pkl                    ← Keep (Render production)
├─ requirements.txt             ← Keep (Render production)
├─ Dockerfile                   ← Keep (Render production)
│
├─ docs/                        ← Organized ✅
├─ lambda/                      ← Organized ✅
├─ docker/                      ← Organized ✅ (local dev only)
│
└─ dev/                         ← Optional: other scripts
   ├─ app.py                    ← Streamlit (not used in Render)
   └─ train.py                  ← Training (not used in Render)
```

**Rationale:**
- ✅ Render only uses: api.py, model.pkl, Dockerfile, requirements.txt
- ✅ Keep those in root (simple, no updates needed)
- ✅ Organize everything else
- ✅ Zero risk to production

---

## Recommendation

### Start with Phase 1 & 2 (Safe):

1. **Organize Lambda files** (no impact on production)
2. **Organize Docker files** (local dev only)
3. **Test everything locally**
4. **Push to GitHub**

### Hold on Phase 3:

- Current structure works fine for production
- Moving src files requires careful updates
- Only reorganize if project grows significantly

### Benefits:
- ✅ Cleaner repository
- ✅ Lambda files documented and shareable
- ✅ Docker files organized
- ✅ Zero risk to production deployment
- ✅ Easy to rollback if needed

---

## Implementation Commands

### Phase 1: Lambda Organization

```powershell
# Already done - just need to update .gitignore
# Remove lambda files from .gitignore
# Push to GitHub
```

### Phase 2: Docker Organization

```powershell
# Create structure
mkdir docker\local

# Move files
mv Dockerfile.api docker\local\
mv Dockerfile.streamlit docker\local\
mv docker-compose.yml docker\local\

# Test
cd docker\local
docker-compose up
```

---

## Decision Matrix

| Action | Risk | Benefit | Recommendation |
|--------|------|---------|----------------|
| **Organize Lambda files** | None | Shareable, documented | ✅ Do it |
| **Organize Docker files** | Low | Cleaner local dev | ✅ Do it |
| **Move src files** | Medium | Organized but risky | ⚠️ Optional |
| **Keep production in root** | None | Simple, safe | ✅ Recommended |

---

## Current vs Proposed (Final)

### Current (Messy but Works):
```
api.py, app.py, train.py, Dockerfile, Dockerfile.api, 
Dockerfile.streamlit, docker-compose.yml, model.pkl, 
new_data.csv, requirements.txt (all in root)
```

### Proposed (Clean & Safe):
```
Production files (root):
├─ api.py, Dockerfile, model.pkl, requirements.txt

Organized files:
├─ docs/ (documentation)
├─ lambda/ (AWS Lambda deployment)
├─ docker/local/ (local development)
└─ dev/ (other scripts: app.py, train.py)
```

**Result:** Clean structure, zero risk to production ✅
