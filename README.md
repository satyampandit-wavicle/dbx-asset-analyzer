# Databricks Inventory Collection Tool

A comprehensive tool for extracting Databricks workspace metadata and compute configurations. This tool helps with environment assessment, migration planning, cost analysis, and compliance audits.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Databricks APIs Used](#databricks-apis-used)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Usage](#usage)
- [Output](#output)
- [Troubleshooting](#troubleshooting)
- [Advanced Usage](#advanced-usage)

---

## 🎯 Overview

This tool provides two main capabilities:

1. **Compute Assessment** - Extracts all cluster, policy, and compute-related configurations
2. **Full Inventory Collection** - Comprehensive extraction of catalogs, tables, jobs, notebooks, users, and more

Perfect for:
- 🔄 Migration planning between Databricks workspaces
- 💰 Cost analysis and optimization
- 🔐 Security and compliance audits
- 📊 Environment documentation
- 🏗️ Infrastructure as Code generation

---

## ✨ Features

### Compute Assessment
- ✅ All cluster configurations (interactive & job clusters)
- ✅ Cluster libraries and dependencies
- ✅ Cluster policies with full definitions
- ✅ Instance pools
- ✅ Global init scripts
- ✅ Cluster permissions (ACLs)

### Full Inventory Collection
- ✅ Unity Catalog: catalogs, schemas, tables, volumes
- ✅ Jobs and workflows
- ✅ Notebooks and workspace files
- ✅ Users, groups, and service principals
- ✅ SQL warehouses
- ✅ Delta Live Tables pipelines
- ✅ ML models and experiments
- ✅ External locations and storage credentials
- ✅ And more...

---

## 🔌 Databricks APIs Used

The compute assessment module interacts with the following Databricks REST APIs through the official Databricks SDK for Python:

### API Endpoints by Resource Type

#### 1. **Clusters API**
- `w.clusters.list()` - Lists all clusters in the workspace
- `w.clusters.get(cluster_id)` - Retrieves detailed configuration for each cluster
  - Extracts ~60 fields including node types, DBR versions, Spark configs, autoscaling, tags, etc.

#### 2. **Libraries API**
- `w.libraries.cluster_status(cluster_id)` - Gets installation status of all libraries on each cluster
  - Identifies library types: PyPI, Maven, JAR, WHL, CRAN, Egg
  - Includes status: PENDING, RESOLVING, INSTALLING, INSTALLED, FAILED, UNINSTALL_ON_RESTART

#### 3. **Cluster Policies API**
- `w.cluster_policies.list()` - Lists all cluster policies
- `w.cluster_policies.get(policy_id)` - Retrieves full policy details including JSON definitions
  - Policy definitions are saved as separate JSON files for readability

#### 4. **Instance Pools API**
- `w.instance_pools.list()` - Lists all instance pools
- `w.instance_pools.get(pool_id)` - Retrieves detailed pool configuration
  - Includes node type, idle instance counts, preloaded Spark versions, disk specs

#### 5. **Global Init Scripts API**
- `w.global_init_scripts.list()` - Lists all global init scripts
- `w.global_init_scripts.get(script_id)` - Retrieves script metadata and content
  - Base64-encoded script content is decoded and saved as `.sh` files

#### 6. **Permissions API**
- `w.permissions.get("clusters", cluster_id)` - Retrieves Access Control Lists (ACLs) for each cluster
  - Extracts users, groups, service principals, and their permission levels
  - Permission levels: CAN_MANAGE, CAN_RESTART, CAN_ATTACH_TO, CAN_USE

### API Call Pattern

The tool follows a two-step pattern for efficiency and reliability:

1. **List Operation** - Retrieves all resource IDs
   - Fails fast on authentication or connection errors
   - Ensures workspace is accessible before detailed extraction

2. **Get Operation** - Fetches detailed configuration for each resource
   - Individual errors are caught and logged
   - Extraction continues even if specific resources fail
   - Allows partial success in case of permission issues

### Total API Calls

For a typical workspace, expect:
- **10 distinct API endpoint types**
- **Actual calls**: ~(2 + N_clusters × 3 + N_policies + N_pools + N_scripts)
  - Example: 10 clusters, 5 policies, 2 pools, 1 init script = ~45 API calls

### Rate Limiting

The Databricks API has generous rate limits:
- Most workspaces: No rate limiting issues
- Large workspaces (100+ clusters): ~30-60 seconds execution time
- The SDK handles retries and throttling automatically

---

## 📦 Prerequisites

Before you begin, ensure you have:

- **Python 3.8+** installed
- **Access to a Databricks workspace** with appropriate permissions
- **Databricks Personal Access Token** or **Service Principal credentials**

### Required Permissions

Your user/service principal needs:
- `CAN_VIEW` on clusters, policies, and instance pools
- `CAN_USE` on catalogs and schemas (for full inventory)
- Workspace user access

---

## 🚀 Quick Start

### Step 1: Clone and Setup

```bash
# Navigate to project directory
cd /path/to/dbx-inventory-collection

# Create virtual environment
python3 -m venv .venv

# Activate virtual environment
source .venv/bin/activate  # On macOS/Linux
# .venv\Scripts\activate   # On Windows

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Credentials

Create a `.env` file in the project root:

```bash
# Create .env file
cat > .env << EOF
ACCESS_TOKEN='your_databricks_token_here'
HOST='your-workspace.azuredatabricks.net'
EOF
```

**How to get your Databricks token:**
1. Log in to your Databricks workspace
2. Click your username in the top-right corner
3. Select "User Settings"
4. Go to "Developer" → "Access tokens"
5. Click "Generate new token"
6. Copy the token (save it securely - you won't see it again!)

### Step 3: Test Connection

```bash
# Make sure virtual environment is activated
source .venv/bin/activate

# Run connection test
python test_connection.py
```

Expected output:
```
✅ Connected as: your.email@company.com
✅ Found 4 catalog(s)
✅ Found 7 cluster(s)
🎉 SUCCESS! Databricks connection is working properly
```

### Step 4: Run Compute Assessment

**Option A: Using the quick start script**
```bash
./run.sh
```

**Option B: Manual execution**
```bash
source .venv/bin/activate
export DATABRICKS_HOST="https://${HOST}"
export DATABRICKS_TOKEN="${ACCESS_TOKEN}"
cd assessment
python run_assessment.py
```

---

## ⚙️ Configuration

### Environment Variables

The tool uses environment variables for authentication. You can set them in two ways:

#### Method 1: Using `.env` file (Recommended)

Create a `.env` file in the project root:

```bash
ACCESS_TOKEN='dapi...'
HOST='adb-1234567890123456.16.azuredatabricks.net'
```

#### Method 2: Export directly

```bash
export DATABRICKS_HOST="https://adb-1234567890123456.16.azuredatabricks.net"
export DATABRICKS_TOKEN="dapi..."
```

### Configuration Options

When running the assessment, you can customize:

```bash
# Specify custom output directory
python run_assessment.py --output-dir /custom/path

# Enable debug logging
python run_assessment.py --log-level DEBUG

# Run specific module
python run_assessment.py --module compute
```

---

## 📖 Usage

### 1. Compute Assessment (Recommended Starting Point)

Extracts all compute-related configurations to CSV files.

```bash
# Quick run
./run.sh

# Or manually
source .venv/bin/activate
cd assessment
python run_assessment.py
```

**What gets extracted:**
- `compute_{timestamp}.csv` - Single combined CSV with all resources:
  - All cluster configurations (~60 fields per cluster)
  - All installed libraries
  - Cluster policies
  - Instance pool configurations
  - Global init scripts
  - Access control lists (permissions)
- `policy_definitions/` - Full policy JSON definitions
- `init_scripts/` - Decoded init script contents
- `extraction_summary_{timestamp}.json` - Summary statistics

Each row in the CSV has a `resource_type` column to identify the resource category.

**Execution time:** ~10-30 seconds (depending on workspace size)

### 2. Full Inventory Collection

**⚠️ Note:** The full inventory collection is designed to run as a Databricks notebook, not as a local script.

To run the full inventory:

1. Upload the notebook to your Databricks workspace:
   ```
   dbx-asset-inventory/notebooks/DBX Inventory Collection.py
   ```

2. Create a new job or run interactively with these parameters:
   ```
   host: "db-host"              # Secret scope key name
   Target_Source: "csv"         # or "delta"
   Storage_Location: "/dbfs/..."  # For CSV output
   env: "prod"                  # Environment name
   max_workers: "5"             # Parallel threads
   ```

3. For Delta output, additionally provide:
   ```
   Catalog: "your_catalog"
   Schema_Name: "inventory"
   ```

See [CLAUDE.md](CLAUDE.md) for detailed notebook usage instructions.

---

## 📊 Output

### Compute Assessment Output Structure

```
assessment/output/
├── compute_20260208_221248.csv
├── extraction_summary_20260208_221248.json
├── policy_definitions/
│   ├── policy_<id>_20260208_221248.json
│   └── ...
└── init_scripts/
    ├── init_script_<id>_20260208_221248.sh
    └── ...
```

### Understanding the Output

#### compute_{timestamp}.csv
Single combined CSV file containing all resource types. Each row includes:
- **resource_type** - Identifies the category: `clusters`, `libraries`, `policies`, `pools`, `init_scripts`, or `permissions`
- All relevant fields for that resource type
- Empty/null values for fields that don't apply to that resource type

**Clusters** include:
- Node types and scaling settings
- Databricks Runtime (DBR) versions
- Spark configurations
- Environment variables
- Azure-specific attributes
- Custom tags and labels

**Libraries** include:
- Library type (pypi, maven, jar, whl, etc.)
- Installation status
- Associated cluster ID

**Policies** include:
- Policy metadata in CSV
- Full JSON definitions saved separately in `policy_definitions/`

**Permissions** include:
- Users, groups, and service principals
- Permission levels (CAN_MANAGE, CAN_RESTART, CAN_ATTACH_TO)

### Analysis Examples

```bash
# View all resource types in the file
cut -d',' -f1 assessment/output/compute_*.csv | sort | uniq -c

# Extract only cluster data
grep "^clusters," assessment/output/compute_*.csv > clusters.csv

# Extract only libraries data
grep "^libraries," assessment/output/compute_*.csv > libraries.csv

# Count resource types
awk -F',' '{print $1}' assessment/output/compute_*.csv | sort | uniq -c

# Find clusters with Photon enabled (in combined file)
grep "^clusters," assessment/output/compute_*.csv | grep "photon_enabled.*true"
```

---

## 🔧 Troubleshooting

### Issue: "Permission denied" errors

**Solution:**
- Ensure your token has the required permissions
- Verify you have `CAN_VIEW` on clusters, policies, and pools
- Check if your token hasn't expired

```bash
# Test your token
curl -H "Authorization: Bearer ${DATABRICKS_TOKEN}" \
     https://${DATABRICKS_HOST}/api/2.0/clusters/list
```

### Issue: "Connection timeout" or "Network error"

**Solution:**
- Check your network connectivity
- Verify the HOST URL is correct (without `https://` prefix in .env)
- Ensure you're not behind a firewall blocking Databricks

### Issue: "Module not found" errors

**Solution:**
```bash
# Reinstall dependencies
source .venv/bin/activate
pip install --upgrade -r requirements.txt
```

### Issue: Empty CSV files or missing data

**Possible causes:**
- No resources of that type exist in workspace
- Insufficient permissions
- API rate limiting (rare)

**Debugging:**
```bash
# Run with debug logging
python run_assessment.py --log-level DEBUG
```

### Issue: "list object has no attribute 'library_statuses'"

**Solution:** This has been fixed in the latest version. Make sure you're using the updated `assessment/compute.py` file.

---

## 🔬 Advanced Usage

### Using in CI/CD Pipelines

```bash
#!/bin/bash
# export_inventory.sh

set -e

# Load credentials from secret manager
export DATABRICKS_TOKEN=$(vault read -field=token secret/databricks)
export DATABRICKS_HOST="https://your-workspace.azuredatabricks.net"

# Run assessment
cd /path/to/dbx-inventory-collection
source .venv/bin/activate
cd assessment
python run_assessment.py --output-dir /output/$(date +%Y%m%d)

# Upload to S3 or archive
aws s3 cp /output/$(date +%Y%m%d) s3://bucket/inventory/ --recursive
```

### Scheduling Regular Extractions

```bash
# Add to crontab for weekly extractions
0 2 * * 0 /path/to/dbx-inventory-collection/run.sh
```

### Running in Databricks Notebook

Upload `assessment/notebook_wrapper.py` and run:

```python
# Databricks notebook source

# Install dependencies
%pip install databricks-sdk pandas

# Import and run
from compute import ComputeExtractor

# Initialize with DBFS output
extractor = ComputeExtractor(output_dir="/dbfs/FileStore/assessment/output")
results = extractor.extract_all()

# Display summary
print(f"Extracted {len(results['clusters'])} clusters")
```

### Comparing Workspaces

```bash
# Extract from workspace 1
export DATABRICKS_HOST="https://workspace1.azuredatabricks.net"
export DATABRICKS_TOKEN="token1"
python run_assessment.py --output-dir output/workspace1

# Extract from workspace 2
export DATABRICKS_HOST="https://workspace2.azuredatabricks.net"
export DATABRICKS_TOKEN="token2"
python run_assessment.py --output-dir output/workspace2

# Compare
diff output/workspace1/clusters_inventory_*.csv output/workspace2/clusters_inventory_*.csv
```

---

## 📚 Additional Resources

- [Databricks SDK Documentation](https://docs.databricks.com/dev-tools/sdk-python.html)
- [Databricks Authentication Guide](https://docs.databricks.com/dev-tools/auth.html)
- [Unity Catalog Documentation](https://docs.databricks.com/data-governance/unity-catalog/index.html)
- [Compute Assessment Details](assessment/README.md)
- [Project Architecture](CLAUDE.md)

---

## 🤝 Contributing

When modifying the tool:

1. Test connection changes with `test_connection.py`
2. Validate CSV output format
3. Update this README if adding new features
4. Follow existing code patterns in `assessment/compute.py`

---

## 📝 Notes

- All output files are timestamped to prevent overwriting
- CSV files use UTF-8 encoding
- Large workspaces may take several minutes to extract
- The tool handles API errors gracefully and continues extraction
- Cluster permissions require additional API calls (slower)

---

## 🎯 Next Steps

After running the assessment:

1. **Open the CSV files** in Excel, Google Sheets, or your favorite tool
2. **Analyze the data**:
   - Which node types are most used?
   - How many clusters use Photon?
   - What DBR versions are in use?
   - Which libraries are commonly installed?
3. **Use for planning**:
   - Migration between workspaces
   - Cost optimization opportunities
   - Compliance and security audits
   - Infrastructure standardization

---

## 📄 License

See project license file for details.

---

## 🆘 Support

If you encounter issues:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review logs with `--log-level DEBUG`
3. Verify permissions and authentication
4. Check [CLAUDE.md](CLAUDE.md) for architecture details

---

**Happy Inventory Collecting! 🚀**
