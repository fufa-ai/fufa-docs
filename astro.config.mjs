// @ts-check
import { readdirSync } from 'node:fs';
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import sitemap from '@astrojs/sitemap';
import starlightLlmsTxt from 'starlight-llms-txt';
import screens from './src/plugins/screens.mjs';

const SITE = 'https://docs.fufa.ai';

// The sidebar follows a new customer through the product, one folder per group.
// Each group lists whatever pages its folder holds, so a page appears because its file exists.
// A group with no pages yet stays out of the sidebar.
const GROUPS = [
	['start', 'Start'],
	['channels', 'Channels'],
	['inbox', 'Inbox'],
	['contacts', 'Contacts'],
	['campaigns', 'Campaigns'],
	['agents', 'Agents'],
	['workflows', 'Workflows'],
	['commerce', 'Commerce'],
	['reports', 'Reports'],
	['workspace', 'Workspace'],
	['mcp', 'Fufa MCP'],
];
const hasPages = (dir) => {
	try {
		return readdirSync(new URL(`./src/content/docs/${dir}`, import.meta.url)).some((f) => /\.mdx?$/.test(f));
	} catch {
		return false;
	}
};
const sidebar = GROUPS.filter(([dir]) => dir === 'start' || hasPages(dir)).map(([dir, label]) => ({
	label,
	items:
		dir === 'start'
			? [{ label: 'What is Fufa', slug: 'index' }, { autogenerate: { directory: dir } }]
			: [{ autogenerate: { directory: dir } }],
}));

// Opens the Fufa chat widget when the page was reached through a link with ?chat=open or #chat.
// The widget has no public open() yet, so this presses its launcher the way a reader would:
// the launcher fires a `toggle` event that the widget listens for. If a later widget version
// adds FufaWidget.open(), that's used instead. The flag is then removed from the address bar,
// so reloading or sharing the page doesn't reopen the chat.
const OPEN_CHAT_FROM_LINK = `(() => {
	const url = new URL(location.href);
	const asked = url.searchParams.get('chat') === 'open' || url.hash === '#chat';
	if (!asked) return;
	url.searchParams.delete('chat');
	if (url.hash === '#chat') url.hash = '';
	history.replaceState(history.state, '', url);
	let tries = 0;
	const open = () => {
		if (window.FufaWidget && typeof window.FufaWidget.open === 'function') return window.FufaWidget.open();
		const launcher = document.querySelector('chat-widget')?.shadowRoot?.querySelector('chat-launcher');
		if (launcher) return launcher.dispatchEvent(new CustomEvent('toggle', { bubbles: true }));
		if (++tries < 40) setTimeout(open, 250);
	};
	if (document.readyState === 'complete') open();
	else addEventListener('load', open);
})();`;

// https://astro.build/config
export default defineConfig({
	site: SITE,
	integrations: [
		screens(),
		starlight({
			title: 'Fufa Docs',
			description:
				'How to set up and run Fufa: connect WhatsApp, live chat, Instagram, email, Telegram and phone, answer customers from one inbox, and deploy AI agents that sell for your store.',
			logo: { src: './src/assets/logo.png', replacesTitle: false },
			favicon: '/favicon.png',
			customCss: ['./src/styles/custom.css', './src/styles/design.css'],
			lastUpdated: true,
			pagination: true,
			routeMiddleware: './src/route-data.ts',
			components: {
				Hero: './src/components/Hero.astro',
				MarkdownContent: './src/components/MarkdownContent.astro',
				PageTitle: './src/components/PageTitle.astro',
				Footer: './src/components/Footer.astro',
				SiteTitle: './src/components/SiteTitle.astro',
				SocialIcons: './src/components/SocialIcons.astro',
			},
			head: [
				{ tag: 'meta', attrs: { property: 'og:site_name', content: 'Fufa Docs' } },
				{ tag: 'meta', attrs: { name: 'twitter:card', content: 'summary' } },
				{ tag: 'link', attrs: { rel: 'alternate', type: 'text/plain', title: 'llms.txt', href: '/llms.txt' } },
				// Fufa's own live chat, so readers can ask a question from any docs page.
				{
					tag: 'script',
					attrs: {
						'data-api-url': 'https://api.fufa.ai/api',
						src: 'https://widget.fufa.ai/snippet.js',
						'data-widget-id': 'wid_hjfxtgn1xxlqcjkgh1tfoccb',
						async: true,
					},
				},
				// Links from outside the docs can open the chat on arrival: add ?chat=open (or #chat)
				// to any docs URL, e.g. https://docs.fufa.ai/channels/whatsapp/?chat=open.
				{ tag: 'script', content: OPEN_CHAT_FROM_LINK },
			],
			plugins: [
				starlightLlmsTxt({
					projectName: 'Fufa',
					description:
						'Fufa is an AI customer platform for online stores. Conversations from WhatsApp, website live chat, Instagram, email, Telegram and phone land in one inbox, and AI agents answer, sell and hand over to the team.',
					details: [
						'Each page covers one task. The page title is the task and the first paragraph is the result.',
						'Every page is also available as plain markdown: add `.md` to its URL, for example `/channels/whatsapp.md`.',
						'UI labels are written exactly as they appear in the Fufa app, in bold.',
					].join('\n'),
					promote: ['index*', 'start/**'],
					customSets: [
						{ label: 'Getting live', description: 'The shortest path from sign-up to a live store: workspace, channels, inbox, team, agent and Shopify.', paths: ['index*', 'start/**', 'channels/**', 'inbox/**', 'workspace/**', 'agents/create-an-agent*', 'commerce/shopify*'] },
						{ label: 'AI agents', description: 'Creating, teaching, testing and deploying Fufa AI agents.', paths: ['agents/**'] },
						{ label: 'Fufa MCP', description: 'Connecting Claude and other AI clients to a Fufa workspace through the Fufa MCP server, and every tool it offers.', paths: ['mcp/**'] },
						{ label: 'Using Fufa every day', description: 'Finding your way around, installing Fufa on your phone, notifications, and working the inbox.', paths: ['start/tour*', 'start/install-on-your-phone*', 'inbox/**'] },
					],
				}),
			],
			sidebar,
		}),
		sitemap(),
	],
});
