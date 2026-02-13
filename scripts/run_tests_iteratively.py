#!/bin/bash

# Define test directory (relative)
DIR="tests/integration"

# Find and exec each Python file found, printing progress bar at bottom
find "$DIR" -name "*.py" | while read filename; do
  # Construct full absolute path to the script for execution purposes
  FULL_PATH="${DIR}${filename}"
  
  echo "Executing: $FULL_PATH"
  python3 "$FULL_PATH"

done

# Clear screen after tasks are done
# clear
