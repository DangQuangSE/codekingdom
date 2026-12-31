import { useEffect, useRef } from "react";
import { TILE_SHEET } from "./tiles";

/** `null` là ô trống, nhìn xuyên xuống lớp dưới. */
export type Tiles = readonly (readonly (number | null)[])[];
export type Stamp = { x: number; y: number; tiles: Tiles };
export type Picture = { columns: number; rows: number; stamps: readonly Stamp[] };

type Props = { picture: Picture; className?: string };

/** Hình trang trí ghép từ các ô vuông, vẽ theo thứ tự các lớp. */
export function TileCanvas({ picture, className }: Props) {
  const canvas = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const context = canvas.current?.getContext("2d");
    if (!context) return;
    const sheet = new Image();
    sheet.onload = () => drawPicture(context, sheet, picture);
    sheet.src = TILE_SHEET.url;
    return () => {
      sheet.onload = null;
    };
  }, [picture]);

  return (
    <canvas
      ref={canvas}
      className={className}
      width={picture.columns * TILE_SHEET.size}
      height={picture.rows * TILE_SHEET.size}
      aria-hidden="true"
    />
  );
}

function drawPicture(
  context: CanvasRenderingContext2D,
  sheet: HTMLImageElement,
  { stamps }: Picture,
) {
  context.clearRect(0, 0, context.canvas.width, context.canvas.height);
  for (const { x, y, tiles } of stamps) {
    tiles.forEach((line, row) =>
      line.forEach((tile, column) => {
        if (tile !== null) drawTile(context, sheet, { tile, x: x + column, y: y + row });
      }),
    );
  }
}

type PlacedTile = { tile: number; x: number; y: number };

function drawTile(
  context: CanvasRenderingContext2D,
  sheet: HTMLImageElement,
  { tile, x, y }: PlacedTile,
) {
  const { size, columns } = TILE_SHEET;
  const sourceX = (tile % columns) * size;
  const sourceY = Math.floor(tile / columns) * size;
  context.drawImage(sheet, sourceX, sourceY, size, size, x * size, y * size, size, size);
}
