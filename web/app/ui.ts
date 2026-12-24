export const API = process.env.NEXT_PUBLIC_API_URL;

export const tone: Record<string, string> = {
    High: "bg-red-100 text-red-800",
    Medium: "bg-amber-100 text-amber-900",
    Low: "bg-emerald-100 text-emerald-800",
};

export const bar: Record<string, string> = {
    High: "bg-red-600",
    Medium: "bg-amber-500",
    Low: "bg-emerald-600",
};

// "grocery_pos" -> "Grocery (in store)"
export function label(category: string) {
    const s = category.replace(/_pos$/, " (in store)").replace(/_net$/, " (online)").replace(/_/g, " ");
    return s.charAt(0).toUpperCase() + s.slice(1);
}

export const money = (n: number) =>
    n.toLocaleString("en-US", { style: "currency", currency: "USD" });