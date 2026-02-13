#!/bin/bash

DIR="/tests/integration"

# Function executed by each script found
execute_script() {
  local filename=$1

  # Construct full absolute path for exec purposes
  FULL_PATH="${DIR}${filename}"

  echo "Executing: $FULL_PATH"
  python3 "$FULL_PATH" &
}

wait_for_all_scripts
cleanup_progress_bar
