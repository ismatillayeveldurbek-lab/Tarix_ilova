// 3D rasmlar (tools/3d da chizilgan). Vite nomiga hash qo‘shadi — telefon keshida uzoq saqlanadi.
const files = import.meta.glob<string>("../assets/3d/*.webp", { eager: true, query: "?url", import: "default" });
const urls: Record<string, string> = {};
for (const [path, url] of Object.entries(files)) urls[path.split("/").pop()!.replace(".webp", "")] = url;

export type ArtName =
  | "registon" | "ziggurat" | "fortress" | "ship" | "rocket" | "cloud"
  | "gem" | "flame" | "chest" | "chest_open" | "glass" | "book" | "cards" | "swords" | "bolt" | "lock"
  | "shield" | "gift" | "target" | "cup_0" | "cup_1" | "cup" | "cup_3";

export const art = (name: ArtName): string => urls[name] ?? "";
/** Liga kubogi: bronza, kumush, oltin, yoqut */
export const cupOf = (tier: number): ArtName => (["cup_0", "cup_1", "cup", "cup_3"] as const)[tier] ?? "cup";

/** Rasmlarni oldindan yuklash (sahifa ochilganda "sakrab" chiqmasin) */
export function preload(...names: ArtName[]): void {
  for (const n of names) new Image().src = art(n);
}
