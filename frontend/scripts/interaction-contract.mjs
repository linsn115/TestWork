import { readFile } from "node:fs/promises";
import { dirname } from "node:path";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");

const checks = [
  {
    file: "src/layouts/AppShell.vue",
    description: "全局操作反馈条",
    includes: ["workspace.actionMessage", "notice-bar", "workspace.clearActionFeedback"],
  },
  {
    file: "src/stores/workspace.ts",
    description: "操作成功和失败反馈状态",
    includes: ["actionMessage", "actionTone", "setActionFeedback", "clearActionFeedback"],
  },
  {
    file: "src/lib/validation.ts",
    description: "轻量表单校验工具",
    includes: ["requiredText", "positiveNumber", "nonEmptyNumberList", "firstInvalid"],
  },
  {
    file: "src/views/ProjectsView.vue",
    description: "项目创建校验",
    includes: [
      "firstInvalid",
      "requiredText(form.project_code",
      "positiveNumber(form.owner_id",
      "createOwner",
      "ownerOptions",
      "workspace.createUser",
    ],
  },
  {
    file: "src/views/RequirementsView.vue",
    description: "需求校验和三向钻取",
    includes: [
      "firstInvalid",
      "openReviewFromRow",
      "openAssetsFromRow",
      "openDeliveryFromRow",
      "reviewTaskId",
      "testPointId",
      "testCaseId",
    ],
  },
  {
    file: "src/views/ReviewsView.vue",
    description: "评审校验和评论/问题项钻取",
    includes: [
      "nonEmptyNumberList",
      "openRequirementFromComment",
      "openAssetsFromIssue",
      "reviewCommentId",
      "reviewIssueId",
    ],
  },
  {
    file: "src/views/TestAssetsView.vue",
    description: "测试资产校验和交付上下文",
    includes: [
      "generatePoints",
      "generateCases",
      "drilldownContextEntries",
      "testCaseVersionId",
      "reviewIssueId",
      "openDelivery",
    ],
  },
  {
    file: "src/views/DeliveryView.vue",
    description: "交付校验和上下文预填",
    includes: [
      "drilldownContextEntries",
      "testCaseVersionId",
      "planForm.test_case_version_id",
      "bugForm.test_case_id",
      "createPlan",
      "createBug",
      "createReport",
    ],
  },
];

const failures = [];

for (const check of checks) {
  const source = await readFile(resolve(root, check.file), "utf8");
  for (const expected of check.includes) {
    if (!source.includes(expected)) {
      failures.push(`${check.description}: ${check.file} missing "${expected}"`);
    }
  }
}

if (failures.length) {
  console.error("Interaction contract check failed:");
  for (const failure of failures) {
    console.error(`- ${failure}`);
  }
  process.exitCode = 1;
} else {
  console.log(`Interaction contract check passed: ${checks.length} source contracts.`);
}
