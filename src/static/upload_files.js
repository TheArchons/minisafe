async function upload_file(file) {
    const response = await fetch("/api/upload/start", {
        method: "POST",
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            name: file.name,
            size: file.size
        })
    })

    const data = await response.json()
    console.log(data)
}

async function upload_files(form) {
    let uploads = []
    for (const file of form.files.files) {
        uploads.push(upload_file(file))
    }

    await Promise.all(uploads)
}
