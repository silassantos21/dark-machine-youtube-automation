import NextAuth from "next-auth";
import Google from "next-auth/providers/google";

async function persistRefreshToken(params: {
  email: string | null | undefined;
  name: string | null | undefined;
  refreshToken: string;
}): Promise<void> {
  if (!params.email) return;

  try {
    const response = await fetch(`${process.env.BACKEND_URL}/api/v1/channels/connect`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Internal-Api-Key": process.env.INTERNAL_API_KEY ?? "",
      },
      body: JSON.stringify({
        google_account_email: params.email,
        name: params.name,
        refresh_token: params.refreshToken,
      }),
    });

    if (!response.ok) {
      console.error("Backend recusou salvar o refresh_token:", response.status, await response.text());
    }
  } catch (error) {
    // Não bloqueia o login por causa disso — mas sem o backend de pé o canal
    // não vai conseguir fazer upload sozinho depois, então isso precisa ficar visível em log.
    console.error("Falha ao chamar /api/v1/channels/connect:", error);
  }
}

const YOUTUBE_SCOPES = [
  "openid",
  "email",
  "profile",
  "https://www.googleapis.com/auth/youtube.upload",
  "https://www.googleapis.com/auth/youtube.readonly",
  "https://www.googleapis.com/auth/yt-analytics.readonly",
].join(" ");

export const { handlers, auth, signIn, signOut } = NextAuth({
  providers: [
    Google({
      clientId: process.env.GOOGLE_CLIENT_ID,
      clientSecret: process.env.GOOGLE_CLIENT_SECRET,
      authorization: {
        params: {
          scope: YOUTUBE_SCOPES,
          // access_type=offline + prompt=consent são obrigatórios para o Google
          // devolver um refresh_token (só vem por padrão no primeiríssimo consentimento).
          access_type: "offline",
          prompt: "consent",
        },
      },
    }),
  ],
  callbacks: {
    async jwt({ token, account }) {
      if (account) {
        token.accessToken = account.access_token;
        token.refreshToken = account.refresh_token;
        token.expiresAt = account.expires_at;

        // account só vem preenchido no momento do login — é aqui, e só aqui,
        // que temos o refresh_token para persistir no backend (o canal precisa
        // dele para fazer upload sozinho depois que a sessão expirar).
        if (account.refresh_token) {
          await persistRefreshToken({
            email: token.email,
            name: token.name,
            refreshToken: account.refresh_token,
          });
        }
      }
      return token;
    },
    async session({ session, token }) {
      session.accessToken = token.accessToken as string | undefined;
      return session;
    },
  },
});
