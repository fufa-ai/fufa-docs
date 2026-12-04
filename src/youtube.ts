/** The video id in a YouTube link: youtu.be/ID, watch?v=ID, /embed/ID or /shorts/ID. */
export function youtubeId(url: string): string | undefined {
	return url.match(/^https:\/\/(?:youtu\.be\/|(?:www\.)?youtube\.com\/(?:watch\?v=|embed\/|shorts\/))([\w-]{11})(?:[?&#]|$)/)?.[1];
}
