# Model Implementation Verification
## Critical Review of Baseline Model Implementations

**Date:** December 9, 2025  
**Status:** ⚠️ **Needs Verification - Some Issues Identified**

---

## ⚠️ Critical Issues Found

### 1. **Fischer & Krauss (2018) - MISIDENTIFIED AS "Deep RL"**

**Problem:** The paper "Deep learning with long short-term memory networks for financial market predictions" is **NOT about Deep RL**. It's about **LSTM networks** for financial predictions.

**What the Paper Actually Describes:**
- Title: "Deep learning with long short-term memory networks for financial market predictions"
- Method: Standard LSTM architecture for stock/crypto prediction
- NOT: Deep Reinforcement Learning

**What I Implemented:**
- ❌ LSTM with policy-like structure (incorrectly labeled as "Deep RL")
- ❌ This was a mistake - the paper describes standard LSTM, not RL

**Correct Approach:**
- Should implement standard LSTM similar to other LSTM baselines
- Remove "Deep RL" label - it's misleading

---

### 2. **CNN-LSTM Ensemble (Livieris et al. 2020)**

**Paper Context:**
- Applied to **GOLD prices**, not cryptocurrency
- Architecture details need verification from original paper

**What I Implemented:**
- Dual-branch architecture with CNN and LSTM branches
- Concatenation of branches before dense layers

**Verification Needed:**
- ✅ Architecture structure seems reasonable (CNN+LSTM ensemble)
- ⚠️ Need to verify exact layer configurations from paper
- ⚠️ Paper was for gold, not crypto - adaptation needed

---

### 3. **Simple LSTM (McNally et al. 2018; Zhao et al. 2020)**

**What I Implemented:**
```python
Sequential([
    LSTM(50, return_sequences=True),
    Dropout(0.2),
    LSTM(50, return_sequences=False),
    Dropout(0.2),
    Dense(1)
])
```

**Verification Needed:**
- ⚠️ Papers may not specify exact architecture (common in ML papers)
- ⚠️ 50 units may not match original papers
- ✅ Structure (2-layer LSTM with dropout) is standard and reasonable

---

### 4. **Random Forest (Sebastião & Godinho 2021)**

**What I Implemented:**
```python
RandomForestRegressor(
    n_estimators=100,
    max_depth=10,
    min_samples_split=5,
    min_samples_leaf=2
)
```

**Verification Needed:**
- ⚠️ Need to verify exact hyperparameters from paper
- ✅ Structure is standard Random Forest (likely correct)
- ⚠️ May need to check if they used classifier vs regressor

---

## 🔍 Detailed Verification Needed

### What We Need to Check:

1. **Exact Architectures from Papers:**
   - Layer sizes, dropout rates, activation functions
   - Number of units in LSTM layers
   - CNN filter sizes and configurations

2. **Training Procedures:**
   - Learning rates, optimizers
   - Batch sizes, epochs
   - Data preprocessing steps

3. **Hyperparameters:**
   - Random Forest: n_estimators, max_depth, etc.
   - LSTM: units, dropout, learning rate
   - CNN-LSTM: filter sizes, pooling

4. **Data Preprocessing:**
   - Normalization methods
   - Feature selection
   - Sequence length/lookback period

---

## ✅ What I Can Confirm

### Correctly Implemented (Based on Standard Practice):

1. **Simple LSTM Structure:**
   - ✅ 2-layer LSTM architecture (standard)
   - ✅ Dropout for regularization (standard)
   - ⚠️ Exact number of units may differ from papers

2. **Random Forest:**
   - ✅ Standard RandomForestRegressor (likely correct)
   - ⚠️ Hyperparameters may need adjustment

3. **CNN-LSTM Architecture:**
   - ✅ Dual-branch design (reasonable for ensemble)
   - ⚠️ Exact configuration needs paper verification

---

## ⚠️ Issues to Address

### Issue 1: Fischer & Krauss (2018) - Wrong Label

**Current:** Labeled as "Deep RL"  
**Reality:** Standard LSTM paper  
**Fix:** Rename to "LSTM (Fischer & Krauss 2018)" or remove

### Issue 2: Hyperparameters May Not Match Papers

**Problem:** Many ML papers don't provide exact hyperparameters  
**Reality:** Common practice is to use reasonable defaults  
**Status:** May need to note "standard implementations with reasonable hyperparameters"

### Issue 3: Data Preprocessing Differences

**Problem:** Papers may use different preprocessing  
**Reality:** We used same preprocessing for fair comparison  
**Status:** This is actually good for fair comparison, but should be noted

---

## 📋 Recommended Actions

### Immediate Fixes:

1. **Fix Fischer & Krauss Label:**
   - Change "Deep RL" to "LSTM" 
   - Or remove this baseline if we have enough others

2. **Add Disclaimers:**
   - Note that implementations use "standard architectures based on paper descriptions"
   - Mention that exact hyperparameters may differ

3. **Document Limitations:**
   - Papers often don't provide full implementation details
   - We used reasonable defaults following standard practices

### For Research Paper:

**Recommended Statement:**
> "Baseline models were implemented following standard architectures described in the referenced papers. Where exact hyperparameters were not specified, we used commonly accepted values from the literature. All models were trained using the same data preprocessing pipeline and evaluation methodology to ensure fair comparison."

---

## 🔍 Verification Steps Needed

### To Properly Verify:

1. **Obtain Original Papers:**
   - Read full papers (not just abstracts)
   - Extract exact architecture details
   - Note any missing implementation details

2. **Check for Code Repositories:**
   - Authors may have published code
   - GitHub repositories with implementations
   - Supplementary materials

3. **Compare Results:**
   - If our results differ significantly from papers, investigate
   - Note: Different data/periods may cause differences

---

## ✅ Current Status Assessment

### Confidence Levels:

| Model | Implementation Confidence | Status |
|-------|--------------------------|--------|
| **Simple LSTM** | 🟡 Medium | Standard architecture, but exact units unknown |
| **CNN-LSTM** | 🟡 Medium | Reasonable structure, need paper verification |
| **Random Forest** | 🟢 High | Standard implementation, likely correct |
| **"Deep RL"** | 🔴 Low | **WRONG LABEL** - Not actually Deep RL |

---

## 📝 Revised Recommendation

### For Your Research Paper:

1. **Honest Disclosure:**
   - State that baseline models use standard implementations
   - Note that exact hyperparameters may vary from papers
   - Emphasize fair comparison (same data, same methodology)

2. **Fix the Deep RL Issue:**
   - Either remove it or correctly label as "LSTM (Fischer & Krauss 2018)"
   - This is a critical error that needs fixing

3. **Focus on Fair Comparison:**
   - The key is that all models use same data and evaluation
   - This makes comparison valid even if architectures aren't identical

---

**Conclusion:** The implementations are reasonable standard versions of these models, but:
- ⚠️ "Deep RL" label is **incorrect** (critical error)
- ⚠️ Exact architectures may differ from papers (common issue)
- ✅ Fair comparison methodology is valid (same data, same evaluation)

**Recommendation:** Fix the Deep RL label immediately and add appropriate disclaimers about implementation details.







