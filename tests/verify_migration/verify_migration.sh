#!/bin/bash

set -e

REPO_ROOT=$(cd "$(dirname "$0")/../.." && pwd)
cd "$REPO_ROOT"

CSV_FILE="repos.csv"

echo "Step 1: Running migration script..."
export PYTHONPATH=$PYTHONPATH:$(pwd)
python scripts/run_migration.py $CSV_FILE

echo ""
echo "Step 2: Cloning destination repository to verify..."
DEST_REPO=$(head -n 1 $CSV_FILE | cut -d',' -f3)
SOURCE_BRANCH=$(head -n 1 $CSV_FILE | cut -d',' -f2)

if [ -z "$DEST_REPO" ] || [ -z "$SOURCE_BRANCH" ]; then
    echo "Error: Could not extract URLs/branch from $CSV_FILE"
    exit 1
fi

TEMP_DIR=$(mktemp -d)

echo "Cloning $DEST_REPO (branch: $SOURCE_BRANCH)..."
git clone --branch $SOURCE_BRANCH $DEST_REPO $TEMP_DIR

echo "Step 3: Creating dummy commit in destination repository..."
cd "$TEMP_DIR"
echo "Migration verified at $(date)" > migration_test_success.txt
git add migration_test_success.txt
git commit -m "Verification: Post-migration dummy commit"
git push origin $SOURCE_BRANCH

echo "Step 4: Verifying commit history..."
echo "--------------------------------------------------"
echo "Recent commit history in $SOURCE_BRANCH branch:"
git log -n 5 --oneline
echo "--------------------------------------------------"

cd "$REPO_ROOT"
rm -rf $TEMP_DIR

echo "Verification process complete!"