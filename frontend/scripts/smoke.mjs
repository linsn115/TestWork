const frontendBaseUrl = process.env.FRONTEND_BASE_URL ?? "http://127.0.0.1:5173";
const backendBaseUrl = process.env.BACKEND_BASE_URL ?? "http://127.0.0.1:8000/api/v1";

const frontendRoutes = [
  "/",
  "/projects",
  "/requirements?requirementId=1",
  "/reviews?requirementId=1&reviewTaskId=1",
  "/assets?requirementId=1&testPointId=1",
  "/delivery?requirementId=1&testCaseId=1",
];

const apiPaths = [
  "/health",
  "/users",
  "/projects",
  "/requirements",
  "/review-tasks",
  "/test-points",
  "/test-cases",
  "/executions/plans",
  "/bugs",
  "/reports",
];

await main();

async function main() {
  const failures = [];

  for (const route of frontendRoutes) {
    const result = await checkFrontend(route);
    if (result) {
      failures.push(result);
    }
  }

  for (const path of apiPaths) {
    const result = await checkApi(path);
    if (result) {
      failures.push(result);
    }
  }

  if (failures.length) {
    console.error("Smoke check failed:");
    for (const failure of failures) {
      console.error(`- ${failure}`);
    }
    process.exitCode = 1;
    return;
  }

  console.log(`Smoke check passed: ${frontendRoutes.length} routes, ${apiPaths.length} API endpoints.`);
}

async function checkFrontend(route) {
  const url = `${frontendBaseUrl}${route}`;
  const response = await request(url);
  if (!response.ok) {
    return `${url} returned ${response.status}`;
  }

  const html = await response.text();
  if (!html.includes('<div id="app"></div>') && !html.includes('<div id="app">')) {
    return `${url} did not return the Vue app shell`;
  }

  return null;
}

async function checkApi(path) {
  const url = `${backendBaseUrl}${path}`;
  const response = await request(url);
  if (!response.ok) {
    return `${url} returned ${response.status}`;
  }

  const payload = await response.json();
  if (payload?.success !== true) {
    return `${url} did not return a successful envelope`;
  }

  if (path !== "/health" && !Array.isArray(payload?.data?.items)) {
    return `${url} did not return a paged list`;
  }

  return null;
}

async function request(url) {
  try {
    return await fetch(url);
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    return {
      ok: false,
      status: message,
      text: async () => "",
      json: async () => ({}),
    };
  }
}
