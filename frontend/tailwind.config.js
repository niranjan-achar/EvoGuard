export default {
    content: ["./index.html", "./src/**/*.{ts,tsx}"],
    theme: {
        extend: {
            colors: {
                base: "#0B0F19",
                panel: "#0F172A",
                accent: "#00EAF7",
            },
            boxShadow: {
                glow: "0 0 24px rgba(0, 234, 247, 0.2)",
            },
            backdropBlur: {
                cyber: "14px",
            },
            fontFamily: {
                sans: ["Inter", "ui-sans-serif", "system-ui"],
                orbitron: ["Orbitron", "sans-serif"],
            },
            keyframes: {
                pulseGlow: {
                    "0%, 100%": { boxShadow: "0 0 0 rgba(0, 234, 247, 0.12)" },
                    "50%": { boxShadow: "0 0 26px rgba(0, 234, 247, 0.24)" },
                },
            },
            animation: {
                pulseGlow: "pulseGlow 2.8s ease-in-out infinite",
            },
        },
    },
    plugins: [],
};
