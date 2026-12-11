import "./globals.css";

export const metadata = {
  title: "Onboarding assistant",
  description: "Ask questions about this project and get answers from its own documentation",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
