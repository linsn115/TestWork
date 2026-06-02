export interface ValidationResult {
  valid: boolean;
  message: string | null;
}

export function requiredText(value: string, label: string): ValidationResult {
  if (!value.trim()) {
    return { valid: false, message: `${label}不能为空` };
  }

  return validResult();
}

export function positiveNumber(value: number, label: string): ValidationResult {
  if (!Number.isFinite(value) || value <= 0) {
    return { valid: false, message: `${label}必须是大于 0 的数字` };
  }

  return validResult();
}

export function nonEmptyNumberList(values: number[], label: string): ValidationResult {
  if (!values.length) {
    return { valid: false, message: `${label}至少需要填写一个有效 ID` };
  }

  return validResult();
}

export function firstInvalid(...results: ValidationResult[]): ValidationResult {
  return results.find((item) => !item.valid) ?? validResult();
}

function validResult(): ValidationResult {
  return { valid: true, message: null };
}
