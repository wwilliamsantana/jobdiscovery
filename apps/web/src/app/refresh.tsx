"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState, useTransition } from "react";
import { requestSync } from "./actions";

export function Refresh({ busy }: { busy: boolean }) {
  const router = useRouter();
  const [pending, start] = useTransition();
  const [message, setMessage] = useState("");
  useEffect(() => {
    const timer = window.setInterval(() => router.refresh(), busy ? 5000 : 60000);
    return () => window.clearInterval(timer);
  }, [busy, router]);
  return <div className="controls">
    <button disabled={pending || busy} onClick={() => start(async () => {
      setMessage(await requestSync());
      router.refresh();
    })}>{pending ? "Solicitando…" : busy ? "Coleta em andamento…" : "Atualizar vagas"}</button>
    <span role="status">{busy ? "Acompanhando a execução." : message}</span>
  </div>;
}
