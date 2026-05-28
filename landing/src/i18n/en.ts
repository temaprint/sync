export default {
  meta: {
    title: "SyncBot — $ rm -rf loneliness // Work together, not alone",
    description:
      "Know when your team is grinding. Sync up without the cringe. A Telegram bot for remote hackers.",
  },
  nav: {
    features: "// features",
    how: "// how",
    try: "$ run syncbot",
  },
  hero: {
    badge: "v1.1.0 — compiled for remote hackers",
    title: ["Remote work =", "`rm -rf social_life`"],
    titleAfter: "// issue fixed.",
    subtitle:
      "SyncBot scans your team's presence IRL. Who's grinding, who's chilling, when's the sync window. No corporate spyware. No Slack spam. Just raw presence data.",
    cta: "$ telegram sync_t3ma_bot",
    note: "// free • no sign-up • 30s boot time",
  },
  problem: {
    label: "$ journalctl -u remote-work --priority=err",
    items: [
      {
        emoji: "FATAL",
        text: 'LonelinessException: typed "anyone online?" and immediately wanted to /dev/null myself',
      },
      {
        emoji: "WARN",
        text: "ZeroHumansDetectedWarning: started coding at 2am while the whole planet sleeps. Again.",
      },
      {
        emoji: "CRINGE",
        text: "SocialErrorException: going to coffee shops just to ping localhost and feel alive",
      },
      {
        emoji: "TIMEOUT",
        text: "SyncFailedError: scheduled a call, but nobody's free. Connection refused.",
      },
      {
        emoji: "SPAM",
        text: 'SlackOverflowError: channel is 90% "you around?" and 10% actual work. Stack overflow imminent.',
      },
    ],
  },
  features: {
    label: "$ syncbot --help",
    items: [
      {
        emoji: "--onboard",
        title: "30s onboarding",
        text: "5 quick questions — timezone, schedule, which Ninja Turtle you are. Done. No forms, no emails, no BS.",
      },
      {
        emoji: "--status",
        title: "One-tap status",
        text: "Grinding. Chilling. Later. Offline. One tap — your whole team knows your vibe instantly.",
      },
      {
        emoji: "--sync-score",
        title: "Sync Score™",
        text: "Algorithm matches timezones, active hours & status. Score 0.87? It's go time. Find your perfect sync window.",
      },
      {
        emoji: "--sync-vote",
        title: "Sync voting",
        text: "Propose a sync → team votes now / 30min / 1h. Consensus = instant call link. Democracy works.",
      },
      {
        emoji: "--team",
        title: "Team vibes",
        text: "Create a team, share invite links, set call URLs. See who's in the zone. Silent co-working — no judgement.",
      },
      {
        emoji: "--no-bs",
        title: "Zero surveillance",
        text: "No tracking pixels. No KPI dashboards. No manager-pleasing metrics. Just vibes, for real.",
      },
    ],
  },
  how: {
    label: "$ cat README.md | grep -i setup",
    steps: [
      {
        num: "$",
        text: "Open the bot. Pick your turtle. Set your timezone. You're online in 30 seconds.",
      },
      {
        num: "$",
        text: "Tap your status — Grinding / Chilling / Later. Team sees it instantly. Sync Score crunches the numbers.",
      },
      {
        num: "$",
        text: "Launch a sync vote → team agrees → call link drops → you ship together. gg ez.",
      },
    ],
  },
  cta: {
    title: "Stop `while(alone) { work(); }`",
    subtitle:
      "Join the grid. Find your sync. Ship faster. Touch grass occasionally.",
    button: "$ open telegram && start syncbot",
    note: "// runs in Telegram • zero installs • boot time: 30 seconds",
  },
  footer: {
    made: "Made with caffeine & sleep deprivation by remote hackers",
    bot: "SyncBot — v1.1.0",
  },
};
