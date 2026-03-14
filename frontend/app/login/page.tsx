"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { saveAuthSession } from "@/lib/auth";
import { authApi } from "@/lib/services";

const loginSchema = z.object({
  email: z.string().email(),
  password: z.string().min(8),
});

const registerSchema = loginSchema.extend({
  full_name: z.string().min(2),
});

type LoginForm = z.infer<typeof loginSchema>;
type RegisterForm = z.infer<typeof registerSchema>;

export default function LoginPage() {
  const router = useRouter();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [error, setError] = useState<string>("");

  const loginForm = useForm<LoginForm>({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: "", password: "" },
  });

  const registerForm = useForm<RegisterForm>({
    resolver: zodResolver(registerSchema),
    defaultValues: { email: "", password: "", full_name: "" },
  });

  const loginMutation = useMutation({
    mutationFn: authApi.login,
    onSuccess: (data) => {
      saveAuthSession(data);
      router.push(data.user.role === "APPLICANT" ? "/applicant" : "/admin");
    },
    onError: () => setError("Login failed. Check credentials."),
  });

  const registerMutation = useMutation({
    mutationFn: authApi.register,
    onSuccess: (data) => {
      saveAuthSession(data);
      router.push("/applicant");
    },
    onError: () => setError("Registration failed. Try another email."),
  });

  return (
    <main className="container-page max-w-lg space-y-4">
      <h1 className="text-2xl font-semibold">Authentication</h1>
      <div className="card space-y-3">
        <div className="flex gap-2">
          <button className="rounded border px-3 py-1" onClick={() => setMode("login")} type="button">
            Login
          </button>
          <button
            className="rounded border px-3 py-1"
            onClick={() => setMode("register")}
            type="button"
          >
            Register
          </button>
        </div>

        {error ? <p className="text-sm text-red-600">{error}</p> : null}

        {mode === "login" ? (
          <form className="space-y-2" onSubmit={loginForm.handleSubmit((v) => loginMutation.mutate(v))}>
            <input className="w-full rounded border p-2" placeholder="Email" {...loginForm.register("email")} />
            <input
              className="w-full rounded border p-2"
              placeholder="Password"
              type="password"
              {...loginForm.register("password")}
            />
            <button className="rounded bg-slate-900 px-3 py-2 text-white" type="submit">
              Sign In
            </button>
          </form>
        ) : (
          <form
            className="space-y-2"
            onSubmit={registerForm.handleSubmit((v) => registerMutation.mutate(v))}
          >
            <input
              className="w-full rounded border p-2"
              placeholder="Full name"
              {...registerForm.register("full_name")}
            />
            <input
              className="w-full rounded border p-2"
              placeholder="Email"
              {...registerForm.register("email")}
            />
            <input
              className="w-full rounded border p-2"
              placeholder="Password"
              type="password"
              {...registerForm.register("password")}
            />
            <button className="rounded bg-slate-900 px-3 py-2 text-white" type="submit">
              Create Account
            </button>
          </form>
        )}
      </div>
    </main>
  );
}
