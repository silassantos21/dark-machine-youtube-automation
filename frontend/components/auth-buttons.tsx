"use client";

import { signIn, signOut } from "next-auth/react";

export function SignInButton() {
  return (
    <button
      onClick={() => signIn("google")}
      className="rounded-md bg-white px-4 py-2 text-sm font-medium text-neutral-900 hover:bg-neutral-200"
    >
      Conectar canal do YouTube
    </button>
  );
}

export function SignOutButton() {
  return (
    <button
      onClick={() => signOut()}
      className="rounded-md border border-neutral-700 px-4 py-2 text-sm font-medium hover:bg-neutral-800"
    >
      Desconectar
    </button>
  );
}
