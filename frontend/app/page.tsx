import { auth } from "@/auth";
import { SignInButton, SignOutButton } from "@/components/auth-buttons";

export default async function DashboardPage() {
  const session = await auth();

  return (
    <main className="mx-auto flex min-h-screen max-w-2xl flex-col items-start justify-center gap-6 px-6">
      <div>
        <h1 className="text-2xl font-semibold">Dark Machine</h1>
        <p className="mt-1 text-sm text-neutral-400">
          Dashboard de controle da produção de vídeos "dark".
        </p>
      </div>

      {session?.user ? (
        <div className="flex w-full flex-col gap-3 rounded-lg border border-neutral-800 p-4">
          <p className="text-sm">
            Conectado como <span className="font-medium">{session.user.email}</span>
          </p>
          <SignOutButton />
        </div>
      ) : (
        <div className="flex w-full flex-col gap-3 rounded-lg border border-neutral-800 p-4">
          <p className="text-sm text-neutral-400">
            Nenhum canal do YouTube conectado ainda.
          </p>
          <SignInButton />
        </div>
      )}
    </main>
  );
}
