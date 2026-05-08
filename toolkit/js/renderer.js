// ============================================
// TEMPLATE RENDERER
// Generates HTML for each asset type
// ============================================

import { BRAND, PLATFORMS, CARD, COVERS } from './theme.js';

// ---- BUSINESS CARD RENDERERS ----

export function renderBusinessCardDarkFront(agent) {
  return `
    <div style="width:${CARD.width}px;height:${CARD.height}px;background:${BRAND.colors.forest};color:${BRAND.colors.cream};font-family:${BRAND.fonts.headline};display:flex;flex-direction:column;justify-content:center;padding:60px 70px;position:relative;overflow:hidden;">
      <div style="position:absolute;right:-40px;bottom:-40px;opacity:0.06;">
        <img src="${BRAND.logos.monogramWhite}" style="width:340px;height:340px;" crossorigin="anonymous" />
      </div>
      <div style="font-size:28px;font-weight:300;letter-spacing:0.2em;text-transform:uppercase;margin-bottom:6px;">${agent.name || 'Agent Name'}</div>
      <div style="font-size:13px;font-weight:300;letter-spacing:0.18em;text-transform:uppercase;color:${BRAND.colors.sage};margin-bottom:40px;">${agent.title || 'Real Estate Specialist'}</div>
      <div style="font-size:12px;font-weight:300;letter-spacing:0.12em;line-height:2.2;color:${BRAND.colors.sageLight};">
        <div>${agent.phone || '(000) 000-0000'}</div>
        <div>${agent.email || 'agent@parkregency.com'}</div>
        <div>${agent.license || 'DRE #00000000'}</div>
      </div>
    </div>`;
}

export function renderBusinessCardDarkBack(agent) {
  return `
    <div style="width:${CARD.width}px;height:${CARD.height}px;background:${BRAND.colors.forest};color:${BRAND.colors.cream};display:flex;align-items:center;justify-content:center;position:relative;">
      <img src="${BRAND.logos.stackedWhite}" style="height:200px;width:auto;opacity:0.9;" crossorigin="anonymous" />
    </div>`;
}

export function renderBusinessCardLightFront(agent) {
  return `
    <div style="width:${CARD.width}px;height:${CARD.height}px;background:${BRAND.colors.cream};color:${BRAND.colors.forest};font-family:${BRAND.fonts.headline};display:flex;flex-direction:column;justify-content:center;padding:60px 70px;position:relative;overflow:hidden;border:1px solid ${BRAND.colors.creamDark};">
      <div style="position:absolute;right:-40px;bottom:-40px;opacity:0.05;">
        <img src="${BRAND.logos.monogramGreen}" style="width:340px;height:340px;" crossorigin="anonymous" />
      </div>
      <div style="font-size:28px;font-weight:300;letter-spacing:0.2em;text-transform:uppercase;margin-bottom:6px;">${agent.name || 'Agent Name'}</div>
      <div style="font-size:13px;font-weight:300;letter-spacing:0.18em;text-transform:uppercase;color:${BRAND.colors.sage};margin-bottom:40px;">${agent.title || 'Real Estate Specialist'}</div>
      <div style="font-size:12px;font-weight:300;letter-spacing:0.12em;line-height:2.2;color:${BRAND.colors.sage};">
        <div>${agent.phone || '(000) 000-0000'}</div>
        <div>${agent.email || 'agent@parkregency.com'}</div>
        <div>${agent.license || 'DRE #00000000'}</div>
      </div>
    </div>`;
}

export function renderBusinessCardLightBack(agent) {
  return `
    <div style="width:${CARD.width}px;height:${CARD.height}px;background:${BRAND.colors.cream};display:flex;align-items:center;justify-content:center;position:relative;border:1px solid ${BRAND.colors.creamDark};">
      <img src="${BRAND.logos.stackedGreen}" style="height:200px;width:auto;" crossorigin="anonymous" />
    </div>`;
}

// ---- EMAIL SIGNATURE ----

export function renderEmailSignature(agent) {
  return `
    <table cellpadding="0" cellspacing="0" border="0" style="font-family:Arial,Helvetica,sans-serif;font-size:13px;color:${BRAND.colors.forest};line-height:1.5;">
      <tr>
        <td style="padding-right:20px;border-right:2px solid ${BRAND.colors.sage};vertical-align:top;">
          <img src="${BRAND.logos.monogramGreen}" width="70" height="70" alt="Park Regency" style="display:block;" />
        </td>
        <td style="padding-left:20px;vertical-align:top;">
          <div style="font-size:16px;font-weight:600;color:${BRAND.colors.forest};margin-bottom:2px;">${agent.name || 'Agent Name'}</div>
          <div style="font-size:12px;color:${BRAND.colors.sage};text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;">${agent.title || 'Real Estate Specialist'} | Park Regency</div>
          <div style="font-size:12px;color:${BRAND.colors.forest};">
            <span>${agent.phone || '(000) 000-0000'}</span>&nbsp;&nbsp;|&nbsp;&nbsp;
            <a href="mailto:${agent.email || ''}" style="color:${BRAND.colors.forest};text-decoration:none;">${agent.email || 'agent@parkregency.com'}</a>
          </div>
          <div style="font-size:11px;color:${BRAND.colors.sage};margin-top:2px;">${agent.license || 'DRE #00000000'}</div>
        </td>
      </tr>
    </table>`;
}

// ---- SOCIAL POST RENDERERS ----

function commonPostStyles(design, w, h) {
  return `width:${w}px;height:${h}px;background:${design.bg};color:${design.textColor};font-family:${BRAND.fonts.headline};display:flex;flex-direction:column;position:relative;overflow:hidden;`;
}

function logoBlock(design, position = 'bottom') {
  const src = design.bg === BRAND.colors.forest || design.bg === BRAND.colors.sage
    ? BRAND.logos.monogramWhite
    : BRAND.logos.monogramGreen;
  const posStyle = position === 'bottom'
    ? 'bottom:30px;left:30px;'
    : 'top:30px;left:30px;';
  return `<img src="${src}" style="position:absolute;${posStyle}height:50px;width:50px;opacity:0.85;" crossorigin="anonymous" />`;
}

function brandBar(design, w) {
  const barBg = design.bg === BRAND.colors.forest ? BRAND.colors.forestDark : BRAND.colors.creamDark;
  const textCol = design.bg === BRAND.colors.forest ? BRAND.colors.sageLight : BRAND.colors.sage;
  return `<div style="position:absolute;bottom:0;left:0;width:${w}px;height:50px;background:${barBg};display:flex;align-items:center;justify-content:space-between;padding:0 30px;">
    <span style="font-size:9px;letter-spacing:0.2em;text-transform:uppercase;color:${textCol};">Park Regency</span>
    <span style="font-size:9px;letter-spacing:0.15em;text-transform:uppercase;color:${textCol};">parkregency.com</span>
  </div>`;
}

export function renderSocialPost(post, agent, platform = 'instagram') {
  const { width: w, height: h } = PLATFORMS[platform];
  const d = post.design;
  const isSquare = platform === 'instagram';
  const isStory = platform === 'story';
  const scale = isStory ? 1.4 : isSquare ? 1 : 0.85;
  const headshot = agent.headshotUrl || '';

  switch (post.design.layout) {
    case 'welcome':
      return renderWelcomePost(post, agent, w, h, d, scale, headshot);
    case 'introduction':
      return renderIntroductionPost(post, agent, w, h, d, scale, headshot);
    case 'quote':
      return renderQuotePost(post, agent, w, h, d, scale);
    case 'expertise':
      return renderExpertisePost(post, agent, w, h, d, scale, headshot);
    case 'area-spotlight':
      return renderAreaSpotlightPost(post, agent, w, h, d, scale);
    case 'just-listed':
      return renderJustListedPost(post, agent, w, h, d, scale);
    case 'open-house':
      return renderOpenHousePost(post, agent, w, h, d, scale);
    case 'sold':
      return renderSoldPost(post, agent, w, h, d, scale);
    case 'testimonial':
      return renderTestimonialPost(post, agent, w, h, d, scale, headshot);
    case 'market-update':
      return renderMarketUpdatePost(post, agent, w, h, d, scale);
    default:
      return `<div style="${commonPostStyles(d, w, h)}align-items:center;justify-content:center;">
        <div style="font-size:${24 * scale}px;letter-spacing:0.2em;text-transform:uppercase;">${post.title}</div>
        ${brandBar(d, w)}
      </div>`;
  }
}

function renderWelcomePost(post, agent, w, h, d, scale, headshot) {
  const headshotSize = Math.round(220 * scale);
  return `<div style="${commonPostStyles(d, w, h)}align-items:center;justify-content:center;padding:${60 * scale}px;">
    <div style="font-size:${11 * scale}px;letter-spacing:0.3em;text-transform:uppercase;color:${d.accentColor};margin-bottom:${20 * scale}px;">Welcome to the Team</div>
    ${headshot ? `<div style="width:${headshotSize}px;height:${headshotSize}px;border-radius:50%;overflow:hidden;margin-bottom:${25 * scale}px;border:3px solid ${d.accentColor};">
      <img src="${headshot}" style="width:100%;height:100%;object-fit:cover;" crossorigin="anonymous" />
    </div>` : `<div style="width:${headshotSize}px;height:${headshotSize}px;border-radius:50%;background:${BRAND.colors.creamDark};margin-bottom:${25 * scale}px;display:flex;align-items:center;justify-content:center;border:3px solid ${d.accentColor};">
      <span style="font-size:${48 * scale}px;font-weight:200;color:${BRAND.colors.sage};">${(agent.name || 'A')[0]}</span>
    </div>`}
    <div style="font-size:${28 * scale}px;font-weight:300;letter-spacing:0.18em;text-transform:uppercase;text-align:center;margin-bottom:${8 * scale}px;">${agent.name || 'Agent Name'}</div>
    <div style="font-size:${12 * scale}px;font-weight:300;letter-spacing:0.2em;text-transform:uppercase;color:${d.accentColor};text-align:center;">${agent.title || 'Real Estate Specialist'}</div>
    <div style="width:40px;height:1px;background:${d.accentColor};margin:${20 * scale}px 0;"></div>
    <div style="font-family:${BRAND.fonts.body};font-size:${14 * scale}px;text-align:center;color:${d.accentColor};font-style:italic;max-width:${400 * scale}px;line-height:1.6;">${agent.specialties || 'Luxury Real Estate'}</div>
    ${logoBlock(d)}
    ${brandBar(d, w)}
  </div>`;
}

function renderIntroductionPost(post, agent, w, h, d, scale, headshot) {
  const headshotSize = Math.round(200 * scale);
  return `<div style="${commonPostStyles(d, w, h)}align-items:center;justify-content:center;padding:${60 * scale}px;">
    <div style="position:absolute;top:0;left:0;right:0;height:${h * 0.45}px;background:${BRAND.colors.forestDark};"></div>
    <div style="position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;">
      ${headshot ? `<div style="width:${headshotSize}px;height:${headshotSize}px;border-radius:50%;overflow:hidden;margin-bottom:${25 * scale}px;border:4px solid ${BRAND.colors.cream};box-shadow:0 8px 32px rgba(0,0,0,0.3);">
        <img src="${headshot}" style="width:100%;height:100%;object-fit:cover;" crossorigin="anonymous" />
      </div>` : `<div style="width:${headshotSize}px;height:${headshotSize}px;border-radius:50%;background:${BRAND.colors.sage};margin-bottom:${25 * scale}px;display:flex;align-items:center;justify-content:center;border:4px solid ${BRAND.colors.cream};">
        <span style="font-size:${56 * scale}px;font-weight:200;color:${BRAND.colors.cream};">${(agent.name || 'A')[0]}</span>
      </div>`}
      <div style="font-size:${11 * scale}px;letter-spacing:0.3em;text-transform:uppercase;color:${d.accentColor};margin-bottom:${12 * scale}px;">Meet Your New Agent</div>
      <div style="font-size:${30 * scale}px;font-weight:300;letter-spacing:0.18em;text-transform:uppercase;text-align:center;margin-bottom:${8 * scale}px;">${agent.name || 'Agent Name'}</div>
      <div style="font-size:${12 * scale}px;font-weight:300;letter-spacing:0.2em;text-transform:uppercase;color:${d.accentColor};">${agent.title || 'Real Estate Specialist'}</div>
      <div style="width:40px;height:1px;background:${d.accentColor};margin:${20 * scale}px 0;"></div>
      <div style="font-family:${BRAND.fonts.body};font-size:${14 * scale}px;text-align:center;color:${d.accentColor};max-width:${380 * scale}px;line-height:1.6;">${agent.areas || 'Your Local Market'}</div>
    </div>
    ${logoBlock(d)}
    ${brandBar(d, w)}
  </div>`;
}

function renderQuotePost(post, agent, w, h, d, scale) {
  return `<div style="${commonPostStyles(d, w, h)}align-items:center;justify-content:center;padding:${80 * scale}px;">
    <div style="position:absolute;top:${40 * scale}px;right:${40 * scale}px;opacity:0.06;">
      <img src="${BRAND.logos.monogramWhite}" style="width:${300 * scale}px;height:${300 * scale}px;" crossorigin="anonymous" />
    </div>
    <div style="position:relative;z-index:1;text-align:center;">
      <div style="font-family:${BRAND.fonts.body};font-size:${72 * scale}px;color:${d.accentColor};line-height:0.5;margin-bottom:${30 * scale}px;">&ldquo;</div>
      <div style="font-family:${BRAND.fonts.body};font-size:${20 * scale}px;font-style:italic;line-height:1.8;max-width:${500 * scale}px;color:${d.textColor};">Excellence is not just a word here, it is a standard.</div>
      <div style="font-family:${BRAND.fonts.body};font-size:${72 * scale}px;color:${d.accentColor};line-height:0.5;margin-top:${20 * scale}px;">&rdquo;</div>
      <div style="width:40px;height:1px;background:${d.accentColor};margin:${30 * scale}px auto;"></div>
      <div style="font-size:${13 * scale}px;font-weight:300;letter-spacing:0.2em;text-transform:uppercase;">${agent.name || 'Agent Name'}</div>
      <div style="font-size:${10 * scale}px;letter-spacing:0.18em;text-transform:uppercase;color:${d.accentColor};margin-top:${6 * scale}px;">${agent.title || 'Real Estate Specialist'} | Park Regency</div>
    </div>
    ${brandBar(d, w)}
  </div>`;
}

function renderExpertisePost(post, agent, w, h, d, scale, headshot) {
  const specialties = (agent.specialties || 'Luxury Estates, Waterfront Properties, Investment Properties').split(',').map(s => s.trim());
  const headshotSize = Math.round(140 * scale);
  return `<div style="${commonPostStyles(d, w, h)}padding:${60 * scale}px;">
    <div style="display:flex;align-items:center;gap:${20 * scale}px;margin-bottom:${30 * scale}px;">
      ${headshot ? `<div style="width:${headshotSize}px;height:${headshotSize}px;border-radius:50%;overflow:hidden;flex-shrink:0;border:3px solid ${d.accentColor};">
        <img src="${headshot}" style="width:100%;height:100%;object-fit:cover;" crossorigin="anonymous" />
      </div>` : ''}
      <div>
        <div style="font-size:${22 * scale}px;font-weight:300;letter-spacing:0.15em;text-transform:uppercase;">${agent.name || 'Agent Name'}</div>
        <div style="font-size:${10 * scale}px;letter-spacing:0.2em;text-transform:uppercase;color:${d.accentColor};margin-top:4px;">${agent.title || 'Real Estate Specialist'}</div>
      </div>
    </div>
    <div style="font-size:${10 * scale}px;letter-spacing:0.25em;text-transform:uppercase;color:${d.accentColor};margin-bottom:${20 * scale}px;">Areas of Expertise</div>
    <div style="display:flex;flex-direction:column;gap:${12 * scale}px;">
      ${specialties.map(s => `
        <div style="display:flex;align-items:center;gap:${12 * scale}px;">
          <div style="width:8px;height:8px;border:1px solid ${d.accentColor};transform:rotate(45deg);flex-shrink:0;"></div>
          <div style="font-family:${BRAND.fonts.body};font-size:${18 * scale}px;letter-spacing:0.05em;">${s}</div>
        </div>
      `).join('')}
    </div>
    <div style="margin-top:auto;font-size:${10 * scale}px;letter-spacing:0.2em;text-transform:uppercase;color:${d.accentColor};">Serving ${agent.areas || 'Your Local Market'}</div>
    ${logoBlock(d)}
    ${brandBar(d, w)}
  </div>`;
}

function renderAreaSpotlightPost(post, agent, w, h, d, scale) {
  return `<div style="${commonPostStyles(d, w, h)}align-items:center;justify-content:center;padding:${60 * scale}px;text-align:center;">
    <div style="position:absolute;inset:0;background:linear-gradient(180deg, transparent 0%, rgba(55,67,43,0.3) 100%);"></div>
    <div style="position:relative;z-index:1;">
      <div style="font-size:${10 * scale}px;letter-spacing:0.3em;text-transform:uppercase;color:${d.accentColor};margin-bottom:${20 * scale}px;">Your Local Expert</div>
      <div style="font-size:${36 * scale}px;font-weight:300;letter-spacing:0.15em;text-transform:uppercase;margin-bottom:${12 * scale}px;">${agent.areas || 'Your Market'}</div>
      <div style="width:50px;height:1px;background:${d.accentColor};margin:0 auto ${20 * scale}px;"></div>
      <div style="font-family:${BRAND.fonts.body};font-size:${16 * scale}px;font-style:italic;color:${d.accentColor};max-width:${400 * scale}px;line-height:1.7;">Add your favorite neighborhood photo behind this template</div>
      <div style="margin-top:${30 * scale}px;font-size:${13 * scale}px;font-weight:300;letter-spacing:0.18em;text-transform:uppercase;">${agent.name || 'Agent Name'}</div>
      <div style="font-size:${10 * scale}px;letter-spacing:0.18em;text-transform:uppercase;color:${d.accentColor};margin-top:${6 * scale}px;">Park Regency</div>
    </div>
    ${brandBar(d, w)}
  </div>`;
}

function renderJustListedPost(post, agent, w, h, d, scale) {
  return `<div style="${commonPostStyles(d, w, h)}">
    <div style="flex:1;background:${BRAND.colors.sage};display:flex;align-items:center;justify-content:center;">
      <span style="font-size:${14 * scale}px;letter-spacing:0.2em;text-transform:uppercase;color:${BRAND.colors.cream};opacity:0.6;">Property Photo</span>
    </div>
    <div style="padding:${30 * scale}px ${40 * scale}px;background:${d.bg};">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:${12 * scale}px;">
        <div style="font-size:${11 * scale}px;letter-spacing:0.25em;text-transform:uppercase;color:${d.accentColor};">Just Listed</div>
        <img src="${BRAND.logos.monogramWhite}" style="height:${30 * scale}px;width:${30 * scale}px;opacity:0.7;" crossorigin="anonymous" />
      </div>
      <div style="font-size:${22 * scale}px;font-weight:300;letter-spacing:0.12em;text-transform:uppercase;margin-bottom:${6 * scale}px;">[Property Address]</div>
      <div style="font-family:${BRAND.fonts.body};font-size:${13 * scale}px;color:${d.accentColor};letter-spacing:0.05em;">[Beds] Bed&nbsp;&nbsp;|&nbsp;&nbsp;[Baths] Bath&nbsp;&nbsp;|&nbsp;&nbsp;[SqFt] Sq Ft&nbsp;&nbsp;|&nbsp;&nbsp;$[Price]</div>
      <div style="margin-top:${12 * scale}px;font-size:${9 * scale}px;letter-spacing:0.15em;text-transform:uppercase;color:${d.accentColor};">${agent.name || 'Agent Name'}&nbsp;&nbsp;|&nbsp;&nbsp;${agent.phone || '(000) 000-0000'}&nbsp;&nbsp;|&nbsp;&nbsp;Park Regency</div>
    </div>
  </div>`;
}

function renderOpenHousePost(post, agent, w, h, d, scale) {
  return `<div style="${commonPostStyles(d, w, h)}align-items:center;justify-content:center;padding:${60 * scale}px;text-align:center;border:1px solid ${BRAND.colors.creamDark};">
    <div style="font-size:${10 * scale}px;letter-spacing:0.3em;text-transform:uppercase;color:${d.accentColor};margin-bottom:${20 * scale}px;">You're Invited</div>
    <div style="font-size:${36 * scale}px;font-weight:200;letter-spacing:0.2em;text-transform:uppercase;margin-bottom:${8 * scale}px;">Open House</div>
    <div style="width:50px;height:1px;background:${d.accentColor};margin:${16 * scale}px auto;"></div>
    <div style="font-family:${BRAND.fonts.body};font-size:${18 * scale}px;margin-bottom:${6 * scale}px;">[Property Address]</div>
    <div style="font-family:${BRAND.fonts.body};font-size:${16 * scale}px;color:${d.accentColor};margin-bottom:${20 * scale}px;">[Saturday, Month Day] | [Time] - [Time]</div>
    <div style="background:${BRAND.colors.cream === d.bg ? BRAND.colors.creamDark : BRAND.colors.forestDark};padding:${16 * scale}px ${30 * scale}px;border-radius:4px;margin-bottom:${24 * scale}px;">
      <div style="font-size:${13 * scale}px;letter-spacing:0.1em;color:${d.accentColor};">[Beds] Bed&nbsp;&nbsp;|&nbsp;&nbsp;[Baths] Bath&nbsp;&nbsp;|&nbsp;&nbsp;[SqFt] Sq Ft</div>
      <div style="font-size:${22 * scale}px;font-weight:300;letter-spacing:0.1em;margin-top:${6 * scale}px;">$[Price]</div>
    </div>
    <div style="font-size:${10 * scale}px;letter-spacing:0.18em;text-transform:uppercase;color:${d.accentColor};">${agent.name || 'Agent Name'}&nbsp;&nbsp;|&nbsp;&nbsp;Park Regency</div>
    <div style="font-size:${10 * scale}px;letter-spacing:0.12em;color:${d.accentColor};margin-top:4px;">${agent.phone || '(000) 000-0000'}</div>
    ${logoBlock(d)}
  </div>`;
}

function renderSoldPost(post, agent, w, h, d, scale) {
  return `<div style="${commonPostStyles(d, w, h)}">
    <div style="flex:1;background:${BRAND.colors.sage};display:flex;align-items:center;justify-content:center;position:relative;">
      <span style="font-size:${14 * scale}px;letter-spacing:0.2em;text-transform:uppercase;color:${BRAND.colors.cream};opacity:0.6;">Property Photo</span>
      <div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);background:${BRAND.colors.forest};padding:${16 * scale}px ${50 * scale}px;">
        <div style="font-size:${32 * scale}px;font-weight:300;letter-spacing:0.3em;text-transform:uppercase;color:${BRAND.colors.cream};">SOLD</div>
      </div>
    </div>
    <div style="padding:${25 * scale}px ${40 * scale}px;background:${d.bg};">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <div>
          <div style="font-size:${18 * scale}px;font-weight:300;letter-spacing:0.12em;text-transform:uppercase;margin-bottom:${4 * scale}px;">[Property Address]</div>
          <div style="font-size:${10 * scale}px;letter-spacing:0.15em;text-transform:uppercase;color:${d.accentColor};">${agent.name || 'Agent Name'}&nbsp;&nbsp;|&nbsp;&nbsp;Park Regency</div>
        </div>
        <img src="${BRAND.logos.monogramWhite}" style="height:${35 * scale}px;width:${35 * scale}px;opacity:0.7;" crossorigin="anonymous" />
      </div>
    </div>
  </div>`;
}

function renderTestimonialPost(post, agent, w, h, d, scale, headshot) {
  return `<div style="${commonPostStyles(d, w, h)}align-items:center;justify-content:center;padding:${70 * scale}px;text-align:center;border:1px solid ${BRAND.colors.creamDark};">
    <div style="font-family:${BRAND.fonts.body};font-size:${72 * scale}px;color:${d.accentColor};line-height:0.5;margin-bottom:${30 * scale}px;">&ldquo;</div>
    <div style="font-family:${BRAND.fonts.body};font-size:${18 * scale}px;font-style:italic;line-height:1.8;max-width:${480 * scale}px;color:${d.textColor};margin-bottom:${24 * scale}px;">[Client testimonial goes here. Replace with your client's words about their experience working with you.]</div>
    <div style="font-family:${BRAND.fonts.body};font-size:${72 * scale}px;color:${d.accentColor};line-height:0.5;margin-bottom:${24 * scale}px;">&rdquo;</div>
    <div style="font-size:${11 * scale}px;letter-spacing:0.15em;text-transform:uppercase;color:${d.accentColor};margin-bottom:${20 * scale}px;">— [Client Name]</div>
    <div style="width:40px;height:1px;background:${d.accentColor};margin-bottom:${20 * scale}px;"></div>
    <div style="display:flex;align-items:center;gap:${12 * scale}px;">
      ${headshot ? `<div style="width:${40 * scale}px;height:${40 * scale}px;border-radius:50%;overflow:hidden;">
        <img src="${headshot}" style="width:100%;height:100%;object-fit:cover;" crossorigin="anonymous" />
      </div>` : ''}
      <div style="text-align:left;">
        <div style="font-size:${11 * scale}px;font-weight:400;letter-spacing:0.15em;text-transform:uppercase;">${agent.name || 'Agent Name'}</div>
        <div style="font-size:${9 * scale}px;letter-spacing:0.12em;text-transform:uppercase;color:${d.accentColor};">Park Regency</div>
      </div>
    </div>
  </div>`;
}

function renderMarketUpdatePost(post, agent, w, h, d, scale) {
  return `<div style="${commonPostStyles(d, w, h)}padding:${50 * scale}px;">
    <div style="margin-bottom:${24 * scale}px;">
      <div style="font-size:${10 * scale}px;letter-spacing:0.25em;text-transform:uppercase;color:${d.accentColor};margin-bottom:${8 * scale}px;">Monthly Market Report</div>
      <div style="font-size:${28 * scale}px;font-weight:300;letter-spacing:0.15em;text-transform:uppercase;">${agent.areas || 'Your Market'}</div>
      <div style="font-family:${BRAND.fonts.body};font-size:${13 * scale}px;color:${d.accentColor};margin-top:${4 * scale}px;">[Month Year]</div>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:${16 * scale}px;margin-bottom:${24 * scale}px;">
      ${[
        { label: 'Median Price', value: '$0,000,000' },
        { label: 'Days on Market', value: '00' },
        { label: 'Active Listings', value: '000' },
        { label: 'Sold This Month', value: '000' },
      ].map(stat => `
        <div style="background:${BRAND.colors.forestDark};padding:${20 * scale}px;border-radius:4px;">
          <div style="font-size:${9 * scale}px;letter-spacing:0.2em;text-transform:uppercase;color:${d.accentColor};margin-bottom:${8 * scale}px;">${stat.label}</div>
          <div style="font-size:${26 * scale}px;font-weight:300;letter-spacing:0.05em;">${stat.value}</div>
        </div>
      `).join('')}
    </div>
    <div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;">
      <div style="font-size:${10 * scale}px;letter-spacing:0.15em;text-transform:uppercase;color:${d.accentColor};">${agent.name || 'Agent Name'} | Park Regency</div>
      <img src="${BRAND.logos.monogramWhite}" style="height:${35 * scale}px;width:${35 * scale}px;opacity:0.7;" crossorigin="anonymous" />
    </div>
  </div>`;
}

// ---- COVER IMAGE RENDERERS ----

export function renderFacebookCover(agent) {
  const w = COVERS.facebook.width, h = COVERS.facebook.height;
  return `<div style="width:${w}px;height:${h}px;background:${BRAND.colors.forest};color:${BRAND.colors.cream};font-family:${BRAND.fonts.headline};display:flex;align-items:center;padding:0 60px;position:relative;overflow:hidden;">
    <div style="position:absolute;right:-20px;top:-20px;opacity:0.04;">
      <img src="${BRAND.logos.monogramWhite}" style="width:340px;height:340px;" crossorigin="anonymous" />
    </div>
    <div style="display:flex;align-items:center;gap:30px;position:relative;z-index:1;">
      <img src="${BRAND.logos.monogramWhite}" style="height:70px;width:70px;opacity:0.9;" crossorigin="anonymous" />
      <div>
        <div style="font-size:24px;font-weight:300;letter-spacing:0.2em;text-transform:uppercase;">${agent.name || 'Agent Name'}</div>
        <div style="font-size:11px;font-weight:300;letter-spacing:0.2em;text-transform:uppercase;color:${BRAND.colors.sage};margin-top:4px;">${agent.title || 'Real Estate Specialist'} | Park Regency</div>
      </div>
    </div>
    <div style="position:absolute;right:60px;top:50%;transform:translateY(-50%);text-align:right;">
      <div style="font-size:10px;letter-spacing:0.18em;text-transform:uppercase;color:${BRAND.colors.sageLight};">${agent.phone || ''}</div>
      <div style="font-size:10px;letter-spacing:0.18em;text-transform:uppercase;color:${BRAND.colors.sageLight};margin-top:4px;">${agent.email || ''}</div>
    </div>
  </div>`;
}

export function renderLinkedInBanner(agent) {
  const w = COVERS.linkedin.width, h = COVERS.linkedin.height;
  return `<div style="width:${w}px;height:${h}px;background:${BRAND.colors.forest};color:${BRAND.colors.cream};font-family:${BRAND.fonts.headline};display:flex;align-items:center;justify-content:center;position:relative;overflow:hidden;">
    <div style="position:absolute;left:60px;top:50%;transform:translateY(-50%);opacity:0.04;">
      <img src="${BRAND.logos.monogramWhite}" style="width:350px;height:350px;" crossorigin="anonymous" />
    </div>
    <div style="text-align:center;position:relative;z-index:1;">
      <img src="${BRAND.logos.stackedWhite}" style="height:120px;width:auto;opacity:0.9;margin-bottom:16px;" crossorigin="anonymous" />
      <div style="font-size:12px;font-weight:300;letter-spacing:0.25em;text-transform:uppercase;color:${BRAND.colors.sage};">${agent.title || 'Real Estate Specialist'}</div>
    </div>
    <div style="position:absolute;bottom:20px;right:60px;font-size:9px;letter-spacing:0.15em;text-transform:uppercase;color:${BRAND.colors.sage};">parkregency.com</div>
  </div>`;
}
