import subprocess
import sys
import datetime
import os

def generate_sbom_report(project_path):
    # Ensure project path exists
    if not os.path.exists(project_path):
        print(f"Error: Path {project_path} does not exist")
        sys.exit(1)

    # Extract project name from path
    project_name = os.path.basename(os.path.normpath(project_path))

    # Output file names
    json_file = "<PATH>/sbom.json"
    date_str = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    html_file = f"<PATH>/sbom-{project_name}-{date_str}.html"

    # Step 1: Generate sbom.json
    print("Generating sbom.json ...")
    subprocess.run(
        ["trivy", "fs", "--timeout", "15m", "--format", "cyclonedx", "--output", json_file, project_path],
        check=True
    )

    # Step 2: Run trivy sbom on the json file
    print("Generating HTML report ...")
    result = subprocess.run(
        ["trivy", "sbom", json_file],
        stdout=subprocess.PIPE,
        text=True,
        check=True
    )

    # Step 3: Save output into HTML file
    with open(html_file, "w") as f:
        f.write("<html><body><pre>\n")
        f.write(result.stdout)
        f.write("\n</pre></body></html>")

    print(f"SBOM report saved to {html_file}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: python {sys.argv[0]} <project_path>")
        sys.exit(1)

    project_path = sys.argv[1]
    generate_sbom_report(project_path)

