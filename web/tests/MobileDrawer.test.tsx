import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { MobileDrawer } from "@/components/shell/MobileDrawer";

vi.mock("next/link", () => ({
  default: ({ children, href, ...props }: React.ComponentProps<"a">) => (
    <a href={href} {...props}>
      {children}
    </a>
  ),
}));

describe("MobileDrawer", () => {
  afterEach(() => {
    document.body.style.removeProperty("overflow");
  });

  it("does not render when closed", () => {
    render(<MobileDrawer open={false} onClose={vi.fn()} currentPath="/" />);

    expect(screen.queryByRole("dialog", { name: "Navigation" })).not.toBeInTheDocument();
  });

  it("calls onClose when the backdrop is clicked", () => {
    const onClose = vi.fn();

    render(<MobileDrawer open onClose={onClose} currentPath="/" />);

    fireEvent.click(screen.getAllByRole("button", { name: "Close navigation" })[0]);

    expect(onClose).toHaveBeenCalledTimes(1);
  });
});
