from fastapi import APIRouter, UploadFile, File, HTTPException, status, Query
from fastapi.responses import FileResponse
from pathlib import Path
import uuid
import shutil
import subprocess
from typing import Literal, Optional
import os
from app.latex_generator import IRDPLaTeXGenerator, WordDocumentParser, DissertationMetadata


router = APIRouter(tags=["process"])


def _compile_latex_to_pdf(working_dir: Path, tex_filename: str) -> Path:
    tex_path = working_dir / tex_filename
    try:
        # Prefer tectonic (self-contained). Fallback to pdflatex if tectonic not available.
        if shutil.which("tectonic") is not None:
            subprocess.run(["tectonic", tex_filename], cwd=working_dir, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            subprocess.run(["pdflatex", "-interaction=nonstopmode", tex_filename], cwd=working_dir, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(["pdflatex", "-interaction=nonstopmode", tex_filename], cwd=working_dir, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as exc:
        raise RuntimeError(f"LaTeX compilation failed: {exc}")
    pdf_path = tex_path.with_suffix(".pdf")
    if not pdf_path.exists():
        raise RuntimeError("PDF not generated")
    return pdf_path


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_and_process(
    file: UploadFile = File(...),
    output: Literal["pdf", "tex"] = Query("pdf", description="Desired output format"),
    mode: Literal["deterministic", "assist"] = Query("deterministic", description="Processing mode")
):
    """Upload a .docx/.doc and synchronously generate processed output (PDF or TEX).

    Returns a job_id to fetch the result via download endpoint.
    """
    # Validate extension
    filename = file.filename or "uploaded"
    ext = (Path(filename).suffix or "").lower()
    if ext not in [".docx", ".doc"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only .docx/.doc files are supported")

    # Prepare workspace
    job_id = str(uuid.uuid4())
    uploads_dir = Path("uploads") / job_id
    output_dir = Path("output") / job_id
    uploads_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Save uploaded file
    src_path = uploads_dir / filename
    with open(src_path, "wb") as dst:
        shutil.copyfileobj(file.file, dst)

    # Parse Word and generate LaTeX (deterministic core)
    try:
        # Prefer pandoc for robust conversion if available
        latex_content = None
        if shutil.which("pandoc") is not None:
            # Use Pandoc to convert docx->tex with sensible defaults
            tex_path = output_dir / "dissertation.tex"
            try:
                subprocess.run([
                    "pandoc", str(src_path),
                    "--from=docx",
                    "--to=latex",
                    "--standalone",
                    "--metadata", "geometry:margin=2.5cm",
                    "--variable", "documentclass=report",
                    "--variable", "classoption=12pt,a4paper,oneside",
                    "--variable", "tables=true",
                    "--variable", "figures=true",
                    "--variable", "listings=true",
                    "--citeproc",
                    "-o", str(tex_path)
                ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if tex_path.exists():
                    with open(tex_path, "r", encoding="utf-8") as f:
                        latex_content = f.read()
                    # Add page breaks before chapters in Pandoc output and enhance formatting
                    import re
                    latex_content = re.sub(r'\\chapter\{', r'\\clearpage\n\\chapter{', latex_content)
                    
                    # Ensure proper table and figure formatting
                    latex_content = re.sub(r'\\begin\{table\}', r'\\begin{table}[H]\n\\centering', latex_content)
                    latex_content = re.sub(r'\\begin\{figure\}', r'\\begin{figure}[H]\n\\centering', latex_content)
                    
                    # Add list of tables and figures if not present
                    if '\\listoftables' not in latex_content:
                        latex_content = re.sub(r'(\\tableofcontents)', r'\\1\n\\newpage\n\\listoftables\n\\newpage\n\\listoffigures', latex_content)
            except Exception:
                latex_content = None

        if latex_content is None:
            # Fallback to existing parser + generator
            parser = WordDocumentParser(str(src_path))
            metadata = parser.extract_metadata()
            chapters = parser.extract_chapters()
            generator = IRDPLaTeXGenerator()
            generator.metadata = metadata if isinstance(metadata, DissertationMetadata) else DissertationMetadata(**metadata.__dict__)
            latex_content = generator.generate_complete_document(chapters)

        tex_path = output_dir / "dissertation.tex"
        with open(tex_path, "w", encoding="utf-8") as f:
            f.write(latex_content)

        # Assist mode (optional, Gemini fixes on flagged content) - placeholder hook
        if mode == "assist" and os.getenv("GEMINI_API_KEY"):
            # For now, keep deterministic output; future: patch equations/tables/captions selectively
            pass

        # Decide on actual output based on environment capabilities
        actual_output = output
        if output == "pdf":
            # If pdflatex is unavailable or compilation fails, fall back to TEX
            try:
                import shutil as _shutil
                if _shutil.which("tectonic") is None and _shutil.which("pdflatex") is None:
                    actual_output = "tex"
                else:
                    _compile_latex_to_pdf(output_dir, tex_path.name)
            except Exception:
                # Any compilation error -> provide TEX instead of failing request
                actual_output = "tex"
    except HTTPException:
        raise
    except Exception as exc:
        # Clean up workspace on failure
        try:
            shutil.rmtree(uploads_dir, ignore_errors=True)
            shutil.rmtree(output_dir, ignore_errors=True)
        finally:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Processing failed: {exc}")

    return {"id": job_id, "status": "completed", "output": actual_output}


@router.get("/download/{id}")
def download_processed(id: str, output: Literal["pdf", "tex"] = Query("pdf"), filename: Optional[str] = Query(None, description="Override the downloaded file name")):
    """Download the processed file for the given job_id."""
    output_dir = Path("output") / id
    if not output_dir.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    if output == "pdf":
        target = output_dir / "dissertation.pdf"
        if not target.exists():
            # If PDF missing, but TEX exists, hint to client
            tex_fallback = output_dir / "dissertation.tex"
            if tex_fallback.exists():
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="PDF not available. Try output=tex")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Processed file not found")
        download_name = filename or "dissertation.pdf"
        return FileResponse(path=target, filename=download_name, media_type="application/pdf")

    # TEX branch
    target = output_dir / "dissertation.tex"
    if not target.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Processed file not found")
    download_name = filename or "dissertation.tex"
    return FileResponse(path=target, filename=download_name, media_type="application/x-tex")


