import { access } from "node:fs/promises";
import path from "node:path";
import { spawn } from "node:child_process";

import {
  type PortfolioLoadResponse,
  type PortfolioSnapshot,
  parsePortfolioLoadResponse,
} from "@/lib/api/contracts";

const repoRoot = path.resolve(process.cwd(), "..");
const pythonCandidates = [
  process.env.MY_ASSET_PYTHON_BIN,
  path.join(repoRoot, ".venv", "bin", "python"),
  "python3",
].filter((value): value is string => Boolean(value));

async function resolvePythonBin(): Promise<string> {
  for (const candidate of pythonCandidates) {
    if (candidate === "python3") {
      return candidate;
    }
    try {
      await access(candidate);
      return candidate;
    } catch {
      continue;
    }
  }
  throw new Error("Unable to resolve a Python runtime for the portfolio bridge");
}

async function runBridge(command: "load" | "save", input?: PortfolioSnapshot): Promise<PortfolioLoadResponse> {
  const pythonBin = await resolvePythonBin();
  const scriptPath = path.join(repoRoot, "api", "data_bridge.py");

  return new Promise((resolve, reject) => {
    const child = spawn(pythonBin, [scriptPath, command], {
      cwd: repoRoot,
      env: process.env,
      stdio: ["pipe", "pipe", "pipe"],
    });

    let stdout = "";
    let stderr = "";

    child.stdout.on("data", (chunk) => {
      stdout += chunk.toString();
    });

    child.stderr.on("data", (chunk) => {
      stderr += chunk.toString();
    });

    child.on("error", (error) => {
      reject(error);
    });

    child.on("close", (code) => {
      if (code !== 0) {
        reject(new Error(stderr.trim() || `Python bridge exited with code ${code}`));
        return;
      }

      try {
        resolve(parsePortfolioLoadResponse(JSON.parse(stdout)));
      } catch (error) {
        reject(error);
      }
    });

    if (command === "save" && input) {
      child.stdin.write(JSON.stringify(input));
    }
    child.stdin.end();
  });
}

export async function loadPortfolioFromPython(): Promise<PortfolioLoadResponse> {
  return runBridge("load");
}

export async function savePortfolioToPython(snapshot: PortfolioSnapshot): Promise<PortfolioLoadResponse> {
  return runBridge("save", snapshot);
}
