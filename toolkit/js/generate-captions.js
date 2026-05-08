// ============================================
// CAPTION GENERATOR
// Produces a complete markdown document with all
// captions, hashtags, and posting tips for an agent
// ============================================

import { POST_TEMPLATES, fillTemplate } from './posts.js';

export function generateCaptionDocument(agent) {
  const name = agent.name || 'Agent Name';
  const date = new Date().toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' });

  let doc = `# Park Regency — Social Media Content Package
## ${name}
Generated: ${date}

---

`;

  // Onboarding posts (1-5)
  doc += `## Onboarding Posts (1–5)\nThese posts introduce ${agent.name?.split(' ')[0] || 'the agent'} to your audience. Post in order over the first 1–2 weeks.\n\n`;

  for (const post of POST_TEMPLATES.filter(p => p.category === 'onboarding')) {
    const caption = fillTemplate(post.caption, agent);
    const hashtags = fillTemplate(post.hashtags, agent);

    doc += `### Post ${post.number}: ${post.title}
**Voice:** ${post.voice === 'company' ? 'Company account' : 'Agent account'}
**Graphic file:** \`${String(post.number).padStart(2, '0')}-${post.id}-instagram.png\` (+ facebook, linkedin, story variants)

**Caption:**
${caption}

**Hashtags:**
${hashtags}

**Posting tip:** ${post.tip}

---

`;
  }

  // Template posts (6-10)
  doc += `## Reusable Templates (6–10)\nThese are ongoing templates. Fill in the [bracketed] fields for each use.\n\n`;

  for (const post of POST_TEMPLATES.filter(p => p.category === 'template')) {
    const caption = fillTemplate(post.caption, agent);
    const hashtags = fillTemplate(post.hashtags, agent);

    doc += `### Post ${post.number}: ${post.title}
**Voice:** ${post.voice === 'company' ? 'Company account' : post.voice === 'client' ? 'Client voice' : 'Agent account'}
**Graphic file:** \`${String(post.number).padStart(2, '0')}-${post.id}-instagram.png\` (+ facebook, linkedin, story variants)

**Caption (fill in [brackets]):**
${caption}

**Hashtags:**
${hashtags}

**Posting tip:** ${post.tip}

---

`;
  }

  // Email signature
  doc += `## Email Signature
Copy the HTML from \`email-signature.html\` and paste into Gmail/Outlook signature settings.
The signature includes: name, title, phone, email, license number, and PR monogram.

---

## Posting Schedule Recommendation

| Week | Day | Post | Account |
|------|-----|------|---------|
| 1 | Tuesday | 1. Welcome to the Team | Company |
| 1 | Thursday | 2. Agent Introduction | Agent |
| 2 | Monday | 3. Why I Chose Park Regency | Agent |
| 2 | Wednesday | 4. My Expertise | Agent |
| 2 | Friday | 5. Market Area Spotlight | Agent |
| 3+ | As needed | 6–10. Templates | Agent |

**Best posting times:** Tuesday–Thursday, 10am–12pm local time
**Instagram:** Use carousel format when possible (first slide = graphic, remaining = photos)
**Stories:** Repost each feed post to Stories within 1 hour of posting
**LinkedIn:** Same content works, but adjust tone slightly more professional
`;

  return doc;
}
