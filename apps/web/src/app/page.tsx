import Link from "next/link";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";

export default function HomePage() {
  return (
    <div className="flex flex-col gap-6">
      <Card>
        <CardContent className="flex flex-col gap-5 py-6">
          <Badge variant="outline" className="w-fit">
            Evidence-first story exploration
          </Badge>
          <div className="flex flex-col gap-3">
            <h1 className="text-3xl font-semibold leading-tight">
              Turn a story into a navigable canonical project.
            </h1>
            <p className="text-[--muted-foreground]">
              Start with a title and a short description, then add either pasted story text or a
              single story file. Phase 1 keeps the scope tight: persist the source, save revisions,
              and reopen a stable overview later.
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <Button asChild>
              <Link href="/projects/new">Create project</Link>
            </Button>
            <Button variant="outline" asChild>
              <Link href="/projects">Open saved projects</Link>
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
