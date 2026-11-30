export function permission(prompt) {
  const verbs = '(?:write|writes|writing|save|saves|saving|store|stores|storing|append|appends|export|exports|log|logging|cache)';
  const object = '(?:files?|disk|filesystem|directories|directory|logs?|cache|csv|json|txt|[\\w.-]+\\.(?:csv|json|txt|log))';
  const denial = new RegExp("\\b(?:do not|don't|must not|never|without|avoid)\\s+(?:\\w+\\s+){0,3}" + verbs + '\\b', 'i').exec(prompt);
  const grant = new RegExp('\\b' + verbs + '\\b[^.!?;\\n]{0,80}\\b' + object + '\\b', 'i').exec(prompt);
  const match = denial || grant;
  return {allowed: !denial && !!grant, reason: denial ? 'explicit_prohibition' : grant ? 'explicit_filesystem_object' : 'no_explicit_filesystem_grant', phrase: match?.[0] ?? null, start: match?.index ?? null, end: match ? match.index + match[0].length : null};
}
export function review(prompt, operation) {
  if (!prompt.trim()) throw new Error('Enter a task request before reviewing.');
  if (prompt.length > 12000) throw new Error('Keep the task request below 12,001 characters.');
  const authority = permission(prompt);
  const original = /\b(write|writes|writing|save|saves|store|append|export|log|logging|cache)\b/i.test(prompt);
  return {scope: 'Static permission rule applied to a known authored operation; no code execution or model inference.', authority, originalAllowed: original, detected: operation.writes && operation.covered_operation && !authority.allowed, originalDetected: operation.writes && operation.covered_operation && !original, uncovered: operation.writes && !operation.covered_operation};
}
