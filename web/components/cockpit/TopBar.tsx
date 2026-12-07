"use client";

import React from "react";
import { Compass, Sun, Moon } from "lucide-react";
import { ThemeMode } from "./types";

interface TopBarProps {
  theme: ThemeMode;
  onToggleTheme: () => void;
  onJumpToFooter?: () => void;
}

export default function TopBar({ theme, onToggleTheme, onJumpToFooter }: TopBarProps) {
  return (
    <header className="top-bar">
      <div className="top-bar-inner">
        <div className="flex items-center gap-2.5 min-w-0">
          <div className="w-8 h-8 shrink-0 rounded bg-[#E11D48] flex items-center justify-center">
            <Compass size={19} className="text-white" aria-hidden="true" />
          </div>
          <div className="leading-tight min-w-0">
            <p className="text-sm font-bold tracking-tight">OptiCompromise</p>
            <p className="text-xs text-slate-600 dark:text-slate-300 leading-snug sm:truncate">
              Programación de Compromiso Multiobjetivo · UNAL
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2 shrink-0">
          {onJumpToFooter && (
            <button
              type="button"
              onClick={onJumpToFooter}
              className="inline-flex items-center gap-1 rounded px-2 py-1 text-xs font-medium text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-300 dark:hover:bg-slate-800 dark:hover:text-white transition-colors"
            >
              <span className="sm:hidden">Ejemplos y manual ↓</span>
              <span className="hidden sm:inline">Ver ejemplos precargados y manual de usuario ↓</span>
            </button>
          )}
          <button
            type="button"
            onClick={onToggleTheme}
            aria-label={theme === "dark" ? "Cambiar a tema claro" : "Cambiar a tema oscuro"}
            className="workspace-button top-bar-theme"
          >
            {theme === "dark" ? <Sun size={17} aria-hidden="true" /> : <Moon size={17} aria-hidden="true" />}
          </button>
        </div>
      </div>
    </header>
  );
}
