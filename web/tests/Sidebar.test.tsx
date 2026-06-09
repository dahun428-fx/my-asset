import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { Sidebar } from "@/components/shell/Sidebar";

vi.mock("next/link", () => ({
  default: ({ children, href, ...props }: React.ComponentProps<"a">) => (
    <a href={href} {...props}>
      {children}
    </a>
  ),
}));

describe("Sidebar", () => {
  it("marks the active route and renders the footer by default", () => {
    render(<Sidebar currentPath="/simulation" />);

    expect(screen.getByRole("link", { name: /자산 시뮬레이션/i })).toHaveAttribute("aria-current", "page");
    expect(screen.getByText("이번 주 운영 포인트")).toBeInTheDocument();
    expect(screen.getByText("My Asset")).toBeInTheDocument();
  });

  it("can hide brand and footer for compact contexts", () => {
    render(<Sidebar currentPath="/history" hideBrand hideFooter />);

    expect(screen.queryByText("My Asset")).not.toBeInTheDocument();
    expect(screen.queryByText("이번 주 운영 포인트")).not.toBeInTheDocument();
    expect(screen.getByRole("link", { name: /연도별 이력/i })).toHaveAttribute("aria-current", "page");
  });
});
