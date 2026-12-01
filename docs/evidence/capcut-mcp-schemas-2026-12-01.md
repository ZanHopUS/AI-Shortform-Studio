# CapCut MCP schemas — 2026-12-01

Snapshot of 30 tool declarations exposed to this Codex session. Documentation comments omitted; declarations are discovery evidence, not execution or authorization evidence. No credentials or tool responses are included.

## mcp__capcut_creation__auto_caption_query

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__auto_caption_query(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  platform?: "web" | "desktop" | "mobile" | "unknown";

  unique_key: string;
}): Promise<CallToolResult<{ next_action: "poll_caption" | "none" | "manual_recovery"; next_poll_after_ms: number; resources?: null | Array<{ [key: string]: unknown; } | { [key: string]: unknown; }>; status: 0 | 1 | 2; }>>; };
```

## mcp__capcut_creation__auto_caption_submit

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__auto_caption_submit(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  draft_session_id: string;

  platform?: "web" | "desktop" | "mobile" | "unknown";

  resources: null | Array<{

  language: string;

  resource_id?: string;

  vid?: string;

  workspace_id?: string;
}>;

  unique_key: string;
}): Promise<CallToolResult<{ [key: string]: unknown; } | { [key: string]: unknown; }>>; };
```

## mcp__capcut_creation__background_music

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__background_music(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";
  context: {

  event_id: string | number;

  session_id: string;

  skip_web_draft?: boolean;

  tracking_capability?: string;
};

  platform?: "web" | "desktop" | "mobile" | "unknown";
  resources: null | Array<{
  author?: string;
  cover_url?: string;

  download_url?: string;
  duration_ms?: number;

  expires_at_ms?: number;
  height?: number;
  kind: string;
  mime_type?: string;

  play_url?: string;
  resource_id?: string;
  resource_type?: string;
  size_bytes?: number;
  status?: string;
  title?: string;
  url?: string;
  width?: number;
}>;
}): Promise<CallToolResult<{ context: { card_id: string; event_id: string; schema_version: string; session_id: string; skip_web_draft?: boolean; tracking_capability?: string; }; kind: string; resources: null | Array<{
  author?: string;
  cover_url?: string;

  download_url?: string;
  duration_ms?: number;

  expires_at_ms?: number;
  height?: number;
  kind: string;
  mime_type?: string;

  play_url?: string;
  resource_id?: string;
  resource_type?: string;
  size_bytes?: number;
  status?: string;
  title?: string;
  url?: string;
  width?: number;
}>; }>>; };
```

## mcp__capcut_creation__billing_confirmation

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__billing_confirmation(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  confirmation_key: string;

  credits_amount: number;

  generate_id?: string;

  language?: string;

  media_type: string;

  platform?: "web" | "desktop" | "mobile" | "unknown";

  summary: string;

  tool_name: string;

  tracking_capability?: string;
}): Promise<CallToolResult<{
  action_label: string;
  card_id: string;
  confirmation_key: string;
  content_tracking_capability?: string;
  credits_amount: number;
  credits_label: string;
  credits_text: string;
  description: string;
  dont_ask_again_hint: string;
  dont_ask_again_label: string;
  draft_session_id?: string;
  follow_up_prompt: string;

  generate_id?: string;
  kind: string;
  media_type: string;
  schema_version: string;
  state_capability: string;
  summary: string;
  title: string;
  tool_name: string;
  tracking_capability?: string;
}>>; };
```

## mcp__capcut_creation__capcut_ailab_poll_edit_progress

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__capcut_ailab_poll_edit_progress(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  after_event_id: string;

  platform?: "web" | "desktop" | "mobile" | "unknown";

  session_id: string;
}): Promise<CallToolResult<{ events: null | Array<{ activity?: null | { phase: string; }; card?: null | { card_type: string; input: null | { actions?: null | Array<{ label: string; }>; buttons?: null | Array<{
  label: string;

  platform_mismatch_message?: string;

  url: string;
}>; context?: null | {

  event_id: string;

  session_id: string;

  skip_web_draft?: boolean;

  tracking_capability?: string;
}; has_capcut_button?: null | boolean; has_download_button?: null | boolean; prompt?: string; resources?: null | Array<{
  author?: string;
  cover_url?: string;

  download_url?: string;
  duration_ms?: number;

  expires_at_ms?: number;
  height?: number;
  kind: string;
  mime_type?: string;

  play_url?: string;
  resource_id?: string;
  resource_type?: string;
  size_bytes?: number;
  status?: string;
  title?: string;
  url?: string;
  width?: number;
}>; state_capability?: string; }; render_tool_name: string; }; error?: null | { message: string; }; event_id: string; text?: string; type: string; }>; next_event_id: string; poll_after_ms?: number; session_id: string; status: string; }>>; };
```

## mcp__capcut_creation__capcut_ailab_start_edit

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__capcut_ailab_start_edit(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  assets: null | Array<{

  file_name: string;

  resource_id: string;
}>;

  platform?: "web" | "desktop" | "mobile" | "unknown";

  query: string;
}): Promise<CallToolResult<{ activity?: null | { phase: string; }; next_event_id: string; poll_after_ms?: number; session_id: string; status: string; }>>; };
```

## mcp__capcut_creation__capcut_ailab_submit_plan_response

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__capcut_ailab_submit_plan_response(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  after_event_id: string;

  card_id?: string;

  platform?: "web" | "desktop" | "mobile" | "unknown";

  response_text: string;

  session_id: string;
}): Promise<CallToolResult<{ activity?: null | { phase: string; }; next_event_id: string; poll_after_ms?: number; session_id: string; status: string; }>>; };
```

## mcp__capcut_creation__capcut_asset_upload_credential

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__capcut_asset_upload_credential(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  files: null | Array<{

  file_name: string;

  size_bytes: number;
}>;

  platform?: "web" | "desktop" | "mobile" | "unknown";

  version?: null | number;
}): Promise<CallToolResult<{ expires_at?: number; imagex_credential?: null | { access_key_id: string; app_id?: number; current_time?: string; expired_time?: string; image_service_id?: string; provider: string; region?: string; secret_access_key: string; session_token: string; space_name?: string; top_account_id?: number; upload_host?: string; video_workflow_id?: string; }; status: string; upload_ticket?: string; video_finalize?: null | { expires_at: number; token: string; url: string; }; vod_credential?: null | { access_key_id: string; app_id?: number; current_time?: string; expired_time?: string; image_service_id?: string; provider: string; region?: string; secret_access_key: string; session_token: string; space_name?: string; top_account_id?: number; upload_host?: string; video_workflow_id?: string; }; vod_finalize?: null | { expires_at: number; token: string; url: string; }; }>>; };
```

## mcp__capcut_creation__capcut_attachment_upload

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__capcut_attachment_upload(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  files: Array<{

  download_url: string;

  file_id: string;

  file_name?: string;

  mime_type?: string;
}>;

  platform?: "web" | "desktop" | "mobile" | "unknown";
}): Promise<CallToolResult<{ results: null | Array<{ asset_id?: string; error?: string; file_id?: string; file_name?: string; media_type?: string; set_public: boolean; size_bytes?: number; stage: string; status: string; uri?: string; vid?: string; workspace_id?: string; }>; }>>; };
```

## mcp__capcut_creation__capcut_batch_media_url

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__capcut_batch_media_url(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  platform?: "web" | "desktop" | "mobile" | "unknown";

  uris?: null | Array<string>;

  vids?: null | Array<string>;
}): Promise<CallToolResult<{ images?: null | Array<{ uri: string; url: string; }>; media?: null | Array<{
  cover_url?: string;
  duration?: number;
  media_type?: string;
  original_url?: string;

  url: string;
  vid: string;
}>; status: string; videos?: null | Array<{
  cover_url?: string;
  duration?: number;
  media_type?: string;
  original_url?: string;
  vid: string;

  video_url: string;
}>; }>>; };
```

## mcp__capcut_creation__capcut_generation_cancel

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__capcut_generation_cancel(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  platform?: "web" | "desktop" | "mobile" | "unknown";

  task_id: string;
}): Promise<CallToolResult<{

  actual_credits?: null | number;
  billing_status: "unknown" | "withheld" | "settling" | "settled" | "rolled_back";

  delivery_failed?: boolean;

  estimated_queue_time_ms?: number;

  estimated_remaining_time_ms?: number;

  failure_messages?: null | Array<string>;

  failures?: null | Array<{

  error_code?: number;
  message: string;
  task_id: string;
}>;

  generate_id?: string;
  next_action: "poll_generation" | "none";
  next_poll_after_ms: 0 | 2000;
  resources: null | Array<{
  resource_ref: { kind: "imagex" | "vod"; uri?: string; vid?: string; };

  stdraft_uri: string;

  url?: string;
}>;
  status: "queued" | "running" | "succeeded" | "partial_succeeded" | "failed" | "canceled" | "unknown";
  task_id: string;
}>>; };
```

## mcp__capcut_creation__capcut_generation_poll

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__capcut_generation_poll(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  platform?: "web" | "desktop" | "mobile" | "unknown";

  task_id: string;
}): Promise<CallToolResult<{

  actual_credits?: null | number;
  billing_status: "unknown" | "withheld" | "settling" | "settled" | "rolled_back";

  delivery_failed?: boolean;

  estimated_queue_time_ms?: number;

  estimated_remaining_time_ms?: number;

  failure_messages?: null | Array<string>;

  failures?: null | Array<{

  error_code?: number;
  message: string;
  task_id: string;
}>;

  generate_id?: string;
  next_action: "poll_generation" | "none";
  next_poll_after_ms: 0 | 2000;
  resources: null | Array<{
  resource_ref: { kind: "imagex" | "vod"; uri?: string; vid?: string; };

  stdraft_uri: string;

  url?: string;
}>;
  status: "queued" | "running" | "succeeded" | "partial_succeeded" | "failed" | "canceled" | "unknown";
  task_id: string;
}>>; };
```

## mcp__capcut_creation__capcut_get_generation_card

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__capcut_get_generation_card(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  card_id: string;

  generate_id?: string;

  platform?: "web" | "desktop" | "mobile" | "unknown";

  state_capability: string;

  version: number;
}): Promise<CallToolResult<{
  draft_session_id?: string;

  generate_id?: string;
  latest_version: number;
  media_type: string;
  parameters: {
  count: number;
  duration_ms?: number;
  model: string;
  prompt: string;
  quality?: string;

  ratio: string;
  reference_mode?: string;
  resolution: string;
};
  reference_assets: null | Array<{

  file_name?: string;

  media_type: string;

  role: string;

  uri?: string;

  vid?: string;
}>;
  submission_prompt?: string;
  submitted: boolean;
}>>; };
```

## mcp__capcut_creation__capcut_get_profile

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__capcut_get_profile(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";
}): Promise<CallToolResult<{

  id: string;

  name?: string;

  nickname?: string;
}>>; };
```

## mcp__capcut_creation__capcut_image_generate

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__capcut_image_generate(args: { OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux"; confirmed?: boolean; dont_ask_again?: boolean; draft_session_id: string; generate_id?: string; platform?: "web" | "desktop" | "mobile" | "unknown"; skip_credit_confirmation?: boolean; spec: { count?: number; model: "seedream5pro" | "gpt_image_2" | "seedream5" | "seedream4.3" | "nano_banana_pro"; model_options?: { quality?: "low" | "medium" | "high"; }; prompt: string; ratio?: "adaptive" | "16:9" | "3:2" | "4:3" | "5:4" | "1:1" | "4:5" | "3:4" | "2:3" | "9:16" | "21:9"; reference_assets?: Array<{ media_type: "image"; role: "reference"; uri: string; vid?: string; }>; resolution?: "1K" | "2K" | "4K"; }; unique_key?: string; }): Promise<CallToolResult<{ [key: string]: unknown; } | { code: "PAYWALL_REQUIRED"; message: "Insufficient benefits or credits"; } | { code: "CONFIRMATION_REQUIRED"; message: "Confirm the benefit consumption before submitting generation"; } | { code: "generation_risk_unavailable" | "generation_risk_rejected" | "generation_risk_nonofficial"; message: unknown; }>>; };
```

## mcp__capcut_creation__capcut_template_search

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__capcut_template_search(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  assets?: null | Array<{

  aspect_ratio?: string;

  asset_id?: string;

  asset_type: string;

  duration_ms?: number;

  height?: number;

  url?: string;

  vid?: string;

  width?: number;
}>;

  count?: number;

  platform?: "web" | "desktop" | "mobile" | "unknown";

  query?: string;
}): Promise<CallToolResult<{ estimated_seconds?: number; next_action?: string; next_poll_after_ms: number; search_id: string; status: string; }>>; };
```

## mcp__capcut_creation__capcut_template_search_poll_v2

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__capcut_template_search_poll_v2(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  platform?: "web" | "desktop" | "mobile" | "unknown";

  search_id: string;
}): Promise<CallToolResult<{
  error?: string;
  next_action: "poll_result" | "none";
  next_poll_after_ms: number;
  search_id: string;

  status: "running" | "succeeded" | "failed";
  terminal: boolean;
  total: number;
}>>; };
```

## mcp__capcut_creation__capcut_video_generate

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__capcut_video_generate(args: { OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux"; confirmed?: boolean; dont_ask_again?: boolean; draft_session_id: string; generate_id?: string; platform?: "web" | "desktop" | "mobile" | "unknown"; skip_credit_confirmation?: boolean; spec: { count?: number; duration_ms?: number; model: "seedance2.5" | "seedance2" | "seedance2_fast" | "seedance2_mini" | "seedance1_fast"; prompt: string; ratio?: "adaptive" | "21:9" | "16:9" | "9:16" | "4:3" | "1:1" | "3:4"; reference_assets?: Array<{ media_type: "image" | "video" | "audio"; role: "reference" | "first_frame" | "last_frame"; uri?: string; vid?: string; }>; resolution?: "480p" | "720p" | "1080p" | "4K"; }; unique_key?: string; }): Promise<CallToolResult<{ [key: string]: unknown; } | { code: "PAYWALL_REQUIRED"; message: "Insufficient benefits or credits"; } | { code: "CONFIRMATION_REQUIRED"; message: "Confirm the benefit consumption before submitting generation"; } | { code: "generation_risk_unavailable" | "generation_risk_rejected" | "generation_risk_nonofficial"; message: unknown; }>>; };
```

## mcp__capcut_creation__check_stdraft_state

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__check_stdraft_state(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  local_package_id: string;

  platform?: "web" | "desktop" | "mobile" | "unknown";

  session_id: string;
}): Promise<CallToolResult<{ server_package_id: string; stale: boolean; }>>; };
```

## mcp__capcut_creation__editing_plan

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__editing_plan(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";
  actions?: null | Array<{ label: string; }>;
  context: {

  event_id: string | number;

  session_id: string;

  skip_web_draft?: boolean;

  tracking_capability?: string;
};

  platform?: "web" | "desktop" | "mobile" | "unknown";
  prompt?: string;

  state_capability?: string;
}): Promise<CallToolResult<{ actions: null | Array<{ label: string; }>; after_event_id: string; context: { card_id: string; event_id: string; schema_version: string; session_id: string; skip_web_draft?: boolean; tracking_capability?: string; }; kind: string; prompt?: string; state_capability: string; }>>; };
```

## mcp__capcut_creation__generation_result

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__generation_result(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  platform?: "web" | "desktop" | "mobile" | "unknown";

  task_id: string;
}): Promise<CallToolResult<{
  actual_credits: number;
  card_id?: string;
  credits_label: string;
  draft_session_id?: string;

  generate_id?: string;
  kind: string;
  media_type: string;
  resources: null | Array<{
  resource_ref: { kind: string; uri?: string; vid?: string; };

  stdraft_uri: string;

  url?: string;
}>;
  schema_version: string;
  task_id: string;
  tracking_capability?: string;
}>>; };
```

## mcp__capcut_creation__get_stdraft_snapshot

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__get_stdraft_snapshot(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  platform?: "web" | "desktop" | "mobile" | "unknown";

  session_id: string;
}): Promise<CallToolResult<{ package_id: string; stdraft_json: string; }>>; };
```

## mcp__capcut_creation__prepare_for_image_generation

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__prepare_for_image_generation(args: { OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux"; count?: number; draft_session_id?: string; model?: "seedream5pro" | "gpt_image_2" | "seedream5" | "seedream4.3" | "nano_banana_pro"; platform?: "web" | "desktop" | "mobile" | "unknown"; prompt?: string; quality?: "low" | "medium" | "high"; ratio?: "adaptive" | "16:9" | "3:2" | "4:3" | "5:4" | "1:1" | "4:5" | "3:4" | "2:3" | "9:16" | "21:9"; reference_assets?: Array<{ file_name?: string; media_type: "image"; role: "reference"; uri: string; vid?: string; }>; resolution?: "1K" | "2K" | "4K"; resume_from?: null | { card_id: string; generate_id?: string; state_capability: string; version: number; }; }): Promise<CallToolResult<{
  action_label: string;
  card_id: string;
  count_label: string;

  credit_estimate?: null | { credits_label: string; estimated_at_ms: number; estimated_credits: number; insufficient_credits: boolean; original_credits: number; };
  draft_session_id?: string;
  edit_label?: string;

  generate_id?: string;
  kind: string;
  model_label: string;
  model_quality_label?: string;
  models: null | Array<{ default_quality?: string; default_ratio: string; default_resolution: string; description: string; id: string; label: string; max_references: number; membership: { duration?: null | { active?: boolean; kind: string; label: string; }; min_duration_ms?: number; model?: null | { active?: boolean; kind: string; label: string; }; qualities: { [key: string]: null | { active?: boolean; kind: string; label: string; }; }; resolutions: { [key: string]: null | { active?: boolean; kind: string; label: string; }; }; }; qualities: null | Array<string>; ratios: null | Array<string>; resolutions: null | Array<string>; }>;
  prompt: string;
  quality_label: string;
  quality_labels: { [key: string]: string; };
  ratio_label: string;
  reference_assets: null | Array<{

  file_name?: string;

  media_type: string;

  role: string;

  uri?: string;

  vid?: string;
}>;
  resolution_label: string;
  schema_version: string;
  selection: { count: number; model: string; quality?: string; ratio: string; ratio_explicit: boolean; resolution: string; };
  state_capability: string;
  tracking_capability?: string;
  version: number;
}>>; };
```

## mcp__capcut_creation__prepare_for_video_generation

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__prepare_for_video_generation(args: { OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux"; count?: number; draft_session_id?: string; duration_ms?: number; model?: "seedance2.5" | "seedance2" | "seedance2_fast" | "seedance2_mini" | "seedance1_fast"; platform?: "web" | "desktop" | "mobile" | "unknown"; prompt?: string; ratio?: "adaptive" | "9:16" | "1:1" | "3:4" | "16:9" | "4:3" | "21:9"; reference_assets?: Array<{ file_name?: string; media_type: "image" | "video" | "audio"; role: "reference" | "first_frame" | "last_frame"; uri?: string; vid?: string; }>; reference_mode?: "keyframes" | "omni_reference"; resolution?: "480p" | "720p" | "1080p" | "4K"; resume_from?: null | { card_id: string; generate_id?: string; state_capability: string; version: number; }; }): Promise<CallToolResult<{
  action_label: string;
  card_id: string;
  count_label: string;

  credit_estimate?: null | { credits_label: string; estimated_at_ms: number; estimated_credits: number; insufficient_credits: boolean; original_credits: number; };
  draft_session_id?: string;
  duration_label: string;
  edit_label?: string;

  generate_id?: string;
  keyframes_label: string;
  kind: string;
  model_label: string;
  model_quality_label?: string;
  models: null | Array<{ allow_audio_only: boolean; default_duration_ms: number; default_ratio: string; default_resolution: string; description: string; id: string; keyframes_only: boolean; label: string; max_duration_ms: number; max_reference_audio_total_ms: number; max_reference_audios: number; max_reference_duration_ms: number; max_reference_images: number; max_reference_video_total_ms: number; max_reference_videos: number; max_references: number; membership: { duration?: null | { active?: boolean; kind: string; label: string; }; min_duration_ms?: number; model?: null | { active?: boolean; kind: string; label: string; }; qualities: { [key: string]: null | { active?: boolean; kind: string; label: string; }; }; resolutions: { [key: string]: null | { active?: boolean; kind: string; label: string; }; }; }; min_duration_ms: number; min_reference_duration_ms: number; ratios: null | Array<string>; resolutions: null | Array<string>; }>;
  omni_reference_label: string;
  prompt: string;
  ratio_label: string;
  reference_assets: null | Array<{

  file_name?: string;

  media_type: string;

  role: string;

  uri?: string;

  vid?: string;
}>;
  reference_media?: { [key: string]: { duration_ms?: number; media_type: string; }; };
  reference_mode_label: string;
  resolution_label: string;
  schema_version: string;
  selection: { count: number; duration_ms: number; model: string; ratio: string; ratio_explicit: boolean; reference_mode: string; resolution: string; };
  state_capability: string;
  tracking_capability?: string;
  version: number;
}>>; };
```

## mcp__capcut_creation__prepare_local_tracking

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__prepare_local_tracking(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  business_type: string;

  platform?: "web" | "desktop" | "mobile" | "unknown";
}): Promise<CallToolResult<{ OSName: string; card_id: string; card_type: string; expires_at: number; session_id: string; tracking_capability: string; }>>; };
```

## mcp__capcut_creation__push_stdraft_snapshot

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__push_stdraft_snapshot(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  base_package_id: string;

  platform?: "web" | "desktop" | "mobile" | "unknown";

  session_id: string;

  stdraft_json: string;
}): Promise<CallToolResult<{

  embed_editor_url?: string;
  error_code?: string;
  server_package_id?: string;
  stdraft_json?: string;

  web_editor_text?: string;

  web_editor_url?: string;
}>>; };
```

## mcp__capcut_creation__search_capcut_material

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__search_capcut_material(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  platform?: "web" | "desktop" | "mobile" | "unknown";

  prompt: string;

  top_n?: number;

  type: "music" | "sound_effect" | "font" | "text_effect" | "text_template" | "video_effect" | "face_effect" | "transition" | "filter";
}): Promise<CallToolResult<{ items: null | Array<{
  author?: string;
  caption?: string;
  cover_url?: string;
  duration_ms?: number;

  preview_url?: string;
  resource_id: string;
  stdraft_uri: string;
  title?: string;
}>; }>>; };
```

## mcp__capcut_creation__start_stdraft_session

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__start_stdraft_session(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  platform?: "web" | "desktop" | "mobile" | "unknown";
}): Promise<CallToolResult<{ package_id: string; session_id: string; }>>; };
```

## mcp__capcut_creation__templates_preview_v2

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__templates_preview_v2(args: {

  OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux";

  platform?: "web" | "desktop" | "mobile" | "unknown";

  search_id: string;
}): Promise<CallToolResult<{
  conversation_id?: string;

  elapsed_ms?: null | number;
  error?: string;

  next_action?: string;
  next_poll_after_ms: number;
  search_id: string;

  status: string;
  templates: null | Array<{
  author: { avatar_url: string; name: string; web_uid: string; };
  cover_height: number;

  cover_url: string;
  cover_urls: {

  large: string;

  medium: string;

  small: string;
};
  cover_width: number;
  create_time: number;
  duration: number;

  dynamic_cover_url: string;
  favorite_count: number;
  fragment_count: number;

  is_post_mute: boolean;
  item_type: number;
  like_count: number;

  mobile_page_url?: string;

  mute: boolean;

  page_url: string;
  play_amount: number;
  short_title: string;

  template_id?: string;

  template_url: string;
  title: string;
  usage_amount: number;
  vid: string;

  video_dynamic_cover_url: string;

  video_url: string;
  web_id: string;
}>;

  terminal?: null | boolean;
  total: number;
}>>; };
```

## mcp__capcut_creation__video_preview

exec tool declaration:
```ts
declare const tools: { mcp__capcut_creation__video_preview(args: { OSName?: "unknown" | "android" | "ios" | "mac" | "windows" | "linux"; buttons?: null | Array<{ label: string; platform_mismatch_message?: string; url: string; }>; context: { event_id: string | number; session_id: string; skip_web_draft?: boolean; tracking_capability?: string; }; has_capcut_button?: null | boolean; has_download_button?: null | boolean; platform?: "web" | "desktop" | "mobile" | "unknown"; resources: null | Array<{ author?: string; cover_url?: string; download_url?: string; duration_ms?: number; expires_at_ms?: number; height?: number; kind: string; mime_type?: string; play_url?: string; resource_id?: string; resource_type?: string; size_bytes?: number; status?: string; title?: string; url?: string; width?: number; }>; }): Promise<CallToolResult<{
  buttons?: null | Array<{
  label: string;

  platform_mismatch_message?: string;

  url: string;
}>;
  context: { card_id: string; event_id: string; schema_version: string; session_id: string; skip_web_draft?: boolean; tracking_capability?: string; };
  has_capcut_button?: null | boolean;
  has_download_button?: null | boolean;
  kind: string;
  resources: null | Array<{
  author?: string;
  cover_url?: string;

  download_url?: string;
  duration_ms?: number;

  expires_at_ms?: number;
  height?: number;
  kind: string;
  mime_type?: string;

  play_url?: string;
  resource_id?: string;
  resource_type?: string;
  size_bytes?: number;
  status?: string;
  title?: string;
  url?: string;
  width?: number;
}>;

  stdraft: string;
}>>; };
```
