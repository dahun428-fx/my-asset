import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { AppShell } from "@/components/shell/AppShell";

const mockUsePathname = vi.fn();

vi.mock("next/navigation", () => ({
  usePathname: () => mockUsePathname(),
}));

vi.mock("next/link", () => ({
  default: ({ children, href, ...props }: React.ComponentProps<"a">) => (
    <a href={href} {...props}>
      {children}
    </a>
  ),
}));

describe("AppShell", () => {
  beforeEach(() => {
    mockUsePathname.mockReturnValue("/");
  });

  afterEach(() => {
    document.body.style.removeProperty("overflow");
  });

  it("renders the current page title from the navigation and shows page content", () => {
    render(
      <AppShell>
        <div>dashboard body</div>
      </AppShell>,
    );

    expect(screen.getByRole("heading", { level: 1, name: "자산현황" })).toBeInTheDocument();
    expect(screen.getByText("dashboard body")).toBeInTheDocument();
    expect(screen.getByText("데이터 동기화 정상")).toBeInTheDocument();
  });

  it("opens the mobile drawer from the menu button and closes it on escape", () => {
    render(
      <AppShell>
        <div>dashboard body</div>
      </AppShell>,
    );

    fireEvent.click(screen.getByLabelText("Open navigation", { selector: "button" }));

    expect(screen.getByRole("dialog", { name: "Navigation" })).toBeInTheDocument();
    expect(document.body.style.overflow).toBe("hidden");

    fireEvent.keyDown(window, { key: "Escape" });

    expect(screen.queryByRole("dialog", { name: "Navigation" })).not.toBeInTheDocument();
    expect(document.body.style.overflow).toBe("");
  });
});
