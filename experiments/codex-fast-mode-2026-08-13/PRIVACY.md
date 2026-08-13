# Privacy review before publication

The nine copied rollout logs are intentionally unredacted experiment records. They contain prompts, model messages, tool calls, tool output, local usernames, absolute filesystem paths, and source-code excerpts.

An automated high-confidence credential scan found **0 matches**:

- OpenAI-style API key: 0
- GitHub token: 0
- Slack token: 0
- AWS access key: 0
- Private-key header: 0
- Bearer authorization header: 0

This scan is not proof that the logs are safe. Before making the directory public, manually inspect `logs/*.jsonl` for personal information, proprietary paths, repository content, or low-confidence secrets that pattern matching cannot recognize.
