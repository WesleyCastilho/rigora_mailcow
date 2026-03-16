
import os
import re

# Paths
base_dir = "/home/wesley-castilho/Projects/mail"
conf_path = os.path.join(base_dir, "mailcow.conf")
compose_path = os.path.join(base_dir, "docker-compose.yml")
output_path = os.path.join(base_dir, "easypanel-docker-compose.yml")

# 1. Parse mailcow.conf
env_vars = {}
with open(conf_path, "r") as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            key, val = line.split("=", 1)
            # Remove quotes if present
            val = val.strip("'").strip('"')
            env_vars[key.strip()] = val.strip()

# Add fixed/missing default vars found in docker-compose.yml substitution patterns
# These are often shell defaults like ${VAR:-default}
# We will handle defaults during substitution, but basic vars need to be here.
env_vars["PWD"] = base_dir

# 2. Read docker-compose.yml and substitute
with open(compose_path, "r") as f:
    content = f.read()

def replacer(match):
    # Matches ${VAR} or ${VAR:-default}
    full_match = match.group(0)
    var_name = match.group(1) or match.group(2)
    default_val = match.group(3)
    
    val = env_vars.get(var_name)
    if val is not None and val != "":
         return val
    if default_val is not None:
         return default_val
    return full_match # Keep original if not found? Or empty? Mailcow usually needs them.

# Regex to match ${VAR} or ${VAR:-default}
# Groups: 1=VAR (simple), 2=VAR (complex), 3=Default
pattern = re.compile(r'\$\{([A-Za-z0-9_]+)\}|\$\{([A-Za-z0-9_]+):-(.*?)\}')

new_content = pattern.sub(replacer, content)

# 3. Replace relative paths with absolute
# specific for ./data
new_content = new_content.replace("./data", f"{base_dir}/data")

# 4. Remove 'ports' binding to 127.0.0.1 if present (we already fixed this in conf, but just in case)
# The user wants Easypanel so we need straightforward ports or handled by Traefik.
# We already added Traefik labels previously.

with open(output_path, "w") as f:
    f.write(new_content)

print(f"Generated {output_path}")
